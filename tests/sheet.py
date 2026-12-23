import sys;from PIL import Image
o,*f=sys.argv[1:];I=[Image.open(x).convert('RGB') for x in f];w,h=I[0].size;c=2 if len(I)>1 else 1;r=(len(I)+c-1)//c;s=Image.new('RGB',(w*c,h*r))
for i,m in enumerate(I):s.paste(m.resize((w,h)),(i%c*w,i//c*h))
s.save(o)
