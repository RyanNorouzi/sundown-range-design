import sys
def L(h):
    h=h.lstrip('#'); c=[int(h[i:i+2],16)/255 for i in (0,2,4)]
    c=[x/12.92 if x<=0.03928 else ((x+0.055)/1.055)**2.4 for x in c]
    return 0.2126*c[0]+0.7152*c[1]+0.0722*c[2]
def cr(a,b):
    la,lb=sorted([L(a),L(b)],reverse=True); return (la+0.05)/(lb+0.05)
bg='#151a1f'
for n,c in [('primary','#f4efe4'),('secondary','#b9b2a4'),('disabled','#6f6a61'),('amber','#ffb454'),('red','#ff4b3a'),('green','#5fd07a'),('teal','#3fb6a8'),('police','#3d8bff'),('violet','#b48cff'),('coral','#ff7a59'),('sky','#6fb3ff')]:
    print(n, round(cr(c,bg),1), 'on raised', round(cr(c,'#1f262d'),1))
print('onaccent/amber', round(cr('#1b1208','#ffb454'),1), 'cream/reddeep', round(cr('#f4efe4','#b3261e'),1), 'white/port', round(cr('#ffffff','#2c6480'),1))
