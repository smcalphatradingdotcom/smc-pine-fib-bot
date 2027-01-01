import torch,torch.nn as nn,torch.nn.functional as F
class SR(nn.Module):
    def __init__(s,nc,scale=4,nf=64):
        super().__init__();s.u=scale
        b=[nn.Conv2d(3,nf,3,1,1),nn.PReLU(nf)]
        for _ in range(nc):b+=[nn.Conv2d(nf,nf,3,1,1),nn.PReLU(nf)]
        b+=[nn.Conv2d(nf,3*scale*scale,3,1,1)];s.body=nn.ModuleList(b);s.ps=nn.PixelShuffle(scale)
    def forward(s,x):
        o=x
        for l in s.body:o=l(o)
        return s.ps(o)+F.interpolate(x,scale_factor=s.u,mode='nearest')
def load(f):
    d=torch.load(f,map_location='cpu',weights_only=True);d=d.get('params',d.get('params_ema',d))
    n=(max(int(k.split('.')[1]) for k in d)-2)//2;m=SR(n);m.load_state_dict(d);return m.eval()
