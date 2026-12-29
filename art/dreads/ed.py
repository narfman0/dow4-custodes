s=open('achillus_clips.py').read()
def sub(a,b):
    global s
    assert a in s,a; s=s.replace(a,b)
sub('(-.15, -.35, .93)','(-.15, .12, .98)'); sub('(-.12, -.3, .93)','(-.15, .12, .98)'); sub('(-.2, -.4, .9)','(-.25, 0, .95)')
sub('c["die_2"] = clip(92, False,','c["die_2"] = clip(92, False, eR=[(0, None), (40, None), (56, (1, -.35, -.2)), (92, (1, -.35, -.2))], eL=[(0, None), (40, None), (56, (1, -.35, -.2)), (92, (1, -.35, -.2))],')
sub('(57, (-37, 50, 13)), (62, (-37, 50, 11)), (92, (-37, 50, 11))','(57, (-38, 52, 12)), (62, (-38, 52, 11)), (92, (-38, 52, 11))')
sub('clip(92, False, eR','clip(92, False, eR')
open('achillus_clips.py','w').write(s)
