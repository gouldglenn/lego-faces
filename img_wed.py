from PIL import Image
import numpy as np



def getIm():    
    im = Image.open('sample_image/test.jpg')
    f_l = int(im.size[0]/150) + 1
    f_w = int(9.6*f_l/7.8)
    lim_x = int(im.size[0]/f_l)*f_l
    lim_y = int(im.size[1]/f_w)*f_w
    limit = lim_x*lim_y
    print(lim_x)
    print(lim_y)
    pix=np.asarray(im)
    pix_sub=pix[:lim_y,:lim_x,:]
    k=pix_sub.reshape(9,11,3,142*87)
    return(k)

photo='sample_image/test.jpg'

dat = getIm()
dat.shape
Image.open(photo).mode
raw=Image.open(photo)
pixel_values=list(raw.getdata())
width, height =raw.size
np.array(pixel_values).reshape((width, height, 3))
ii = np.asarray(Image.open(photo))
ii[:,:,0].shape


# I.Decoupage de la table en pieces de lego
w_nb = 75 #Nombre de pieces de lego en largeur
w_px = int(1280/w_nb) #Nombre de pixels par la largeur de la piece

# On trouve l'equivalent en pixels de ce que ca represente en hauteur
w_lego=7.8
h_lego=9.6
h_px=int(h_lego*w_px/w_lego)

h_nb=int(960/h_px) #Nombre de pieces de lego en hauteur

# II.On enleve les pixels "en trop" (reste de la division)
h_lim=h_nb*h_px
w_lim=w_nb*w_px

dat_sub=ii[:h_lim,:w_lim,:]
dat_rav=np.ravel(dat_sub)
dat_rav[:100]
dat_sub_resh=np.reshape(dat_sub, (3,h_nb*w_nb,h_px,w_px,))


# Testing
dat_test = ii[:6,:8,:]
dat_test
tt = dat_test.transpose()

test = tt[:,:,:]
tt
tt[0,:,:].reshape(4,2,3,2)


#test.shape
#test.transpose([1,0])
#test
#test.reshape(3,4,2,6).transpose(0,1,3,2).reshape(3,4,2,3,2).transpose(0,1,2,4,3)


# PROD
tt_prod=dat_sub.transpose([2,0,1])
tt_prod[0,:10,:10]
tt_pt=tt_prod.reshape(3,h_nb,h_px,(w_nb*w_px)).transpose(0,1,3,2) #.reshape(3,h_nb,h_px,w_nb,w_px).transpose(0,1,2,4,3)
tt_pt[0,:,:,:]
tt_pt.shape
tt_pt2=tt_pt.reshape(3,h_nb,w_nb,w_px,h_px).transpose(0,1,2,4,3)
tt_pt2.shape



tt_pt2[0,1,1,:,:]
tt_prod[0,14:28,12:24]

final = np.apply_over_axes(np.mean,tt_pt2,[3,4]).reshape(3,h_nb,w_nb).transpose(1,2,0)
final = final.astype(np.uint8)

exp=Image.fromarray(final,'RGB')
exp.show()

import pandas as pd
family_color = 'Blue'
lego_col = pd.read_csv('data/palette.csv', sep=';')#,sep='\t')
lego_col=lego_col[(lego_col['family_color']==family_color) & (lego_col['Active']==1)]
res=[]
for i in range(lego_col.shape[0]):
    res.append(tuple(lego_col[['R','G','B']].iloc[i]))

#res = [res ,list(lego_col[['ID']].values)]

def distance(p1):
    return (res[np.argmin(np.sqrt(np.apply_along_axis(np.sum,1,np.power(p1-res,2))))])

def ids(p1):
    return (np.argmin(np.sqrt(np.apply_along_axis(np.sum,1,np.power(p1-res,2)))))

pp=np.apply_along_axis(distance,2,final)
ppIds=np.apply_along_axis(ids,2,final)

pp = pp.astype(np.uint8)
exp2=Image.fromarray(pp,'RGB')
exp2.show()
exp2.save('outputs/res.jpg')

expIds=pd.DataFrame(ppIds)
expIds.to_csv('outputs/Ids.csv')

lego_col['Index']=range(lego_col.shape[0])


np.apply_along_axis(tuple,2,final)


vv = np.vectorize(distance)
np.vectorize(print, final, 2)

pp=np.apply_along_axis(distance,2,final)
pp = pp.astype(np.uint8)
exp2=Image.fromarray(pp,'RGB')
exp2.show()


pp.shape
p1_=final[0,0,:]**2
res[np.argmin(distance(p1_))]
k=np.power(p1_-res,2)
k[:,0]
k.shape

ttuple = np.vectorize(tuple)
ttt = np.apply_along_axis(ttuple, final,2)

