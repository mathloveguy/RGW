"""Two competing cash and methane claims at an Onça-sized site. See ONCA.md."""
import csv
import sys
from liquid import screen

VOLUME = 1.8 * 86400 * 330  # one relevant line only
RATE = (611e6 / 978e6) / 5  # indicative 2023 network bill per kWh at 5 BRL/USD
OXYGEN = 1.2  # kg O2 transferred per kWh, illustrative EPA value


def line(name, ox, share, people=1_000_000, cost=4, price=RATE, years=10):
    # Every kg oxidized before the project is excluded from the emissions claim.
    # Assume zero oxidation afterwards outside the controlled gas branch.
    # Only the blower expense actually retired can count as another saving.
    concentration = 20
    removable = concentration / 1000 * ox * 4 / OXYGEN
    # screen() is currency-linear. Use USD throughout, including avoided expenses.
    row = dict(case=name, m3_year=VOLUME, mg_L=concentration, to_meter=.90, used=.85,
               destruction=.97, base_escape=1-ox, residual_escape=1, electric_yield=.35,
               kWh_m3=.020, EUR_kWh=price, service_EUR_m3=.003,
               saved_EUR_m3=price*removable*share, fixed_EUR_year=0,
               installed_EUR=people*cost, years=years, rate=.10)
    z = screen(row)
    recoverable = z['max_capital_EUR']
    margin = z['annual_margin_EUR']
    # Check with a direct calculation independent of the screen's discounting code.
    crf = .1 / (1 - 1.1**-years)
    electricity = (.020*.90*.85*.97*.35*50/3.6 - .020) * VOLUME
    direct = (electricity + removable*VOLUME*share)*price - .003*VOLUME - cost*people*crf
    assert abs(direct-margin) <= .51
    assert abs(z['avoided_CH4_t'] - VOLUME*concentration/1e6*(.873-ox)) <= .00051
    return dict(case=name, baseline_oxidized=ox, blower_saving_share=share,
                years=years, kWh_price_USD=round(price,6), installed_USD=cost*people,
                incremental_power_kWh=z['net_kWh'],
                blower_cost_avoided_USD=round(VOLUME*removable*share*price),
                annual_margin_USD=margin, max_installed_USD=recoverable,
                required_USD_kWh=round((cost*people*crf+.003*VOLUME)
                                       / (electricity+VOLUME*removable*share),4),
                avoided_CH4_t=z['avoided_CH4_t'])


if __name__ == '__main__':
    rows = [line('no_blower_savings', .30, 0),
            line('low_oxidation_ceiling', .30, 1),
            line('field_transfer_half', .80, .5),
            line('field_transfer_ceiling', .80, 1),
            line('zero_abatement_boundary', .873, 1),
            line('longer_life', .80, 1, years=15),
            line('twenty_year_life', .80, 1, years=20),
            line('all_people', .80, 1, people=1_500_000),
            line('upper_capital', .80, 1, people=1_500_000, cost=8),
            line('hypothetical_high_price', .80, 1, price=.20),
            line('high_price_half', .80, .5, price=.20),
            line('high_price_low_oxidation', .30, 1, price=.20)]
    out = csv.DictWriter(sys.stdout,fieldnames=list(rows[0]),lineterminator='\n')
    out.writeheader()
    out.writerows(rows)
