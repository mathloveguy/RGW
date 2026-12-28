from contract import winner
a,_=winner()
assert a['n']==1
print(*[a[k] for k in ['capacity','half_Pa','binding_kJ','water','speed_factor','ratio','hot','end']])
