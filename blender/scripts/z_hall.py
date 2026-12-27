import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pl import *
reset(); z = Zone('hall', 1024, 30, 'B'); z.z0 = 0; H = 7
z.floor(-20, 38.4, 20, 66, 0, 'terrazzo'); z.ceil(-20, 38.4, 20, 66, H, 'concrete', tint=(.5, .5, .5)); z.room(-20, 38.4, 20, 66, 0, H, 'concrete', {'S': [(-8, 8, .7, 3.3)]}, (.62, .60, .56), col=False)
[z.lbox(-8, 38.2, h - .001, 8, 38.4, h + .001, 'plaster', 'zZ') for h in (.7, 3.3)]
for i in range(11): y = 40.8 + i * 2.2; [fluor(z, x, y, H, 2.2, 'X', 'r%d' % i, (.93, 1, .95), 30, hang=1.1) for x in (-14, -7, 0, 7, 14)]
[z.lcyl(x, y, .4, 0, H, 'tilew', (.7, .7, .66), 18, False) for x in (-17.6, 17.6) for y in (43, 50, 57, 64)]; ex(z, 0, 65.95, 5.6, 9, 1.15, 0, (0, 0, 2048, 256)); la(z, TM(0, 65.98, 3.9) @ Rm(math.pi / 2), [(.001, .0), (1.05, .0), (1.14, .05), (1.12, .14), (1.0, .14), (.98, .08), (.001, .08)], '#c9a24a', 'chrome', 40); z.mark('clock2', 0, 65.88, 3.9, 0, r=.95)
z.mark('crowd', 0, 40.8, 0, 180, rows=11, cols=21, dx=1.62, dy=2.2); z.probes(-18, 40, 18, 65, 1.3, 5)
z.go([((0, 36, 1.5), (0, 60, 2.2), 24)], 128, exp=.5)
