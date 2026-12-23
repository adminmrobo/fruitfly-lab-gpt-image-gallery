import cv2,math,json,sys
CASC=cv2.CascadeClassifier(__import__('os').path.join(__import__('os').path.dirname(__file__) or '.','lbpcascade_animeface.xml'))
def face(img):
  g=cv2.equalizeHist(cv2.cvtColor(img,cv2.COLOR_BGR2GRAY))
  h=img.shape[0];fs=CASC.detectMultiScale(g,1.05,4,minSize=(max(24,h//40),)*2)
  return max(fs,key=lambda f:f[2]*f[3]) if len(fs) else None
def measure(img,kp):
  """kp: COCO17 [[x,y,c]] of main person. returns dict or None"""
  f=face(img)
  if f is None or kp is None: return dict(ok=False,why='no_face' if f is None else 'no_pose')
  x,y,w,h=[int(v) for v in f]
  if kp[5][2]<.3 or kp[6][2]<.3: return dict(ok=False,why='no_shoulders',face=h)
  sw=math.dist(kp[5][:2],kp[6][:2])
  r=dict(ok=True,face=h,shoulder=round(sw,1),head_sh=round(h/sw,3))
  an=[kp[i] for i in (15,16) if kp[i][2]>.3]
  # 등신은 서 있는 전신일 때만 (엉덩이 < 무릎 < 발목 순서로 아래, 다리가 상체보다 충분히 김)
  hip=[kp[i] for i in (11,12) if kp[i][2]>.3];kn=[kp[i] for i in (13,14) if kp[i][2]>.3]
  standing=False
  if an and hip and kn:
    hy=sum(p[1] for p in hip)/len(hip);ky=sum(p[1] for p in kn)/len(kn);ay=max(p[1] for p in an)
    sy=(kp[5][1]+kp[6][1])/2
    standing = hy<ky<ay and (ay-hy) > 1.4*(hy-sy) > 0
  r['standing']=standing
  if an and standing:
    foot=max(a[1] for a in an)+0.04*(max(a[1] for a in an)-y)
    top=y-0.12*h
    r['heads']=round((foot-top)/(h*1.15),2)
  return r
