#!/usr/bin/env python3
"""Extract public Michigan utility sales of CAPACITY from PUDL FERC EQR.

Use one or more named quarters. Reads only the Parquet footer, possible
seller columns, then matching groups. No personal/identity table is used.
See MICHIGAN_SALES.md for the observation boundary and snapshot.
"""

import argparse
import csv
import hashlib
import io
import re
import subprocess
import tempfile
from pathlib import Path

import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.parquet as pq

BASE = "https://s3.us-west-2.amazonaws.com/pudl.catalyst.coop/ferceqr/core_ferceqr__transactions"
IDS = ("C000191", "C000415")
FIELDS = """year_quarter seller_company_id_ferc transaction_unique_id seller_company_name
customer_company_name contract_service_agreement_id transaction_begin_date transaction_end_date
trade_date type_of_rate timezone class_name term_name increment_name increment_peaking_name
product_name rate_units point_of_delivery_balancing_authority point_of_delivery_specific_location
transaction_quantity price standardized_quantity standardized_price total_transaction_charge""".split()


class Remote(io.RawIOBase):
    """Keep a single Parquet range in memory. Reject changed or full responses."""

    def __init__(self, quarter):
        if not re.fullmatch(r"202[1-6]q[1-4]", quarter):
            raise ValueError(quarter)
        self.url = f"{BASE}/{quarter}.parquet"
        self.etag = None
        self.bytes_read = 0
        self.request_count = 0
        self.size = None
        self.at = 0
        self.start = 0
        self.buf = b""
        tail = self.get("-65536", 65536)
        if tail[-4:] != b"PAR1":
            raise ValueError("Expected a Parquet dataset")
        n = int.from_bytes(tail[-8:-4], "little") + 8
        assert 8 < n < 32 * 1024**2
        self.footer = self.get(f"-{n}", n)
        self.meta = pq.read_metadata(pa.BufferReader(b"PAR1" + self.footer))
        self.table = pq.ParquetFile(self, metadata=self.meta, pre_buffer=False)

    def get(self, spec, limit):
        if limit > 32 * 1024**2:
            raise ValueError("Unexpected row group size")
        with tempfile.TemporaryDirectory() as d:
            headers = Path(d) / "headers"
            cmd = [
                "curl",
                "-fsSL",
                "--max-time",
                "100",
                "--retry",
                "2",
                "--max-filesize",
                str(limit),
                "--dump-header",
                str(headers),
                "--range",
                spec,
            ]
            if self.etag:
                cmd.extend(["--header", "If-Match: " + self.etag])
            body = subprocess.check_output(cmd + [self.url])
            fields = {
                k.lower(): v.strip()
                for line in headers.read_text().splitlines()
                if ":" in line
                for k, v in [line.split(":", 1)]
            }
        rg = re.fullmatch(r"bytes (\d+)-(\d+)/(\d+)", fields["content-range"])
        if not rg:
            raise ValueError("Expected a public partial response")
        low, high, total = map(int, rg.groups())
        if self.size is None:
            self.size = total
            self.etag = fields["etag"]
        if (
            total != self.size
            or fields["etag"] != self.etag
            or high - low + 1 != len(body)
            or len(body) != limit
            or low != (total - limit if spec.startswith("-") else int(spec.split("-")[0]))
        ):
            raise ValueError("Source or range changed")
        self.bytes_read += len(body)
        self.request_count += 1
        return body

    def seekable(self):
        return True

    def readable(self):
        return True

    def tell(self):
        return self.at

    def seek(self, offset, whence=0):
        self.at = (0, self.at, self.size)[whence] + offset
        if not 0 <= self.at <= self.size:
            raise ValueError("Out of range")
        return self.at

    def read(self, n=-1):
        n = min(self.size - self.at, n if n >= 0 else self.size)
        j = self.at - self.start
        if j < 0 or j + n > len(self.buf):
            raise IOError("Unexpected request outside selected columns")
        self.at += n
        return self.buf[j : j + n]

    def columns(self, idx, fields):
        g = self.meta.row_group(idx)
        cols = [g.column(self.meta.schema.names.index(f)) for f in fields]
        bounds = [
            (c.dictionary_page_offset or c.data_page_offset, c.total_compressed_size) for c in cols
        ]
        lo = min(x for x, n in bounds)
        end = max(x + n for x, n in bounds)
        self.start = lo
        self.buf = self.get(f"{lo}-{end - 1}", end - lo)
        return self.table.read_row_group(idx, columns=fields, use_threads=False)

    def possible(self, i, key, values):
        c = self.meta.row_group(i).column(self.meta.schema.names.index(key))
        s = c.statistics
        return not s or not s.has_min_max or any(s.min <= x <= s.max for x in values)


def retrieve(quarter, out):
    ds = Remote(quarter)
    groups = [
        i
        for i in range(ds.meta.num_row_groups)
        if ds.possible(i, "seller_company_id_ferc", IDS)
        and ds.possible(i, "product_name", ["CAPACITY"])
    ]
    print(quarter, ds.etag, ds.size, len(groups), "candidate groups", flush=True)
    key = "seller_company_id_ferc"
    query = pa.array(IDS)
    matched = 0
    records = []
    for i in groups:
        sellers = ds.columns(i, [key])
        if not pc.any(pc.is_in(sellers[key], value_set=query)).as_py():
            continue
        data = ds.columns(i, FIELDS)
        eligible = pc.is_in(data[key], value_set=query)
        matched += pc.sum(eligible).as_py()
        mask = pc.and_(eligible, pc.equal(data["product_name"], "CAPACITY"))
        records.extend(data.filter(mask).to_pylist())
    print(
        quarter,
        "seller rows",
        matched,
        "capacity rows",
        len(records),
        "bytes",
        ds.bytes_read,
        "requests",
        ds.request_count,
        flush=True,
    )
    fp = out / f"{quarter}.csv"
    with fp.open("w", newline="") as f:
        w = csv.DictWriter(f, FIELDS, lineterminator="\n")
        w.writeheader()
        w.writerows(records)
    print(fp.name, hashlib.sha256(fp.read_bytes()).hexdigest(), flush=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("folder", type=Path)
    ap.add_argument("quarters", nargs="+")
    args = ap.parse_args()
    for q in args.quarters:
        retrieve(q, args.folder)
