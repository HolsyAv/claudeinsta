import sys
from PIL import Image
o,*f=sys.argv[1:]; I=[Image.open(x).convert('RGB') for x in f]; w,h=540,675
s=Image.new('RGB',(w*len(I),h))
for i,m in enumerate(I): s.paste(m.resize((w,h)),(w*i,0))
s.save(o)
