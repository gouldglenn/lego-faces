from PIL import Image
import numpy as np
import pandas as pd


def distance(array, p1):
    return (array[np.argmin(np.sqrt(np.apply_along_axis(np.sum,1,np.power(p1-array,2))))])


def ids(array, p1):
    return (np.argmin(np.sqrt(np.apply_along_axis(np.sum,1,np.power(p1-array,2)))))


def getIm(image_path):
    im = Image.open(image_path)
    f_l = int(im.size[0]/150) + 1
    f_w = int(9.6*f_l/7.8)
    lim_x = int(im.size[0]/f_l)*f_l
    lim_y = int(im.size[1]/f_w)*f_w
    print(lim_x)
    print(lim_y)
    pix = np.asarray(im)
    pix_sub = pix[:lim_y, :lim_x, :]
    k = pix_sub.reshape(9, 11, 3, 142*87)
    return k


def transform_image(image_path='./sample_image/test.jpg'):

    ii = np.asarray(Image.open(image_path))

    # I.Decoupage de la table en pieces de lego
    w_nb = 75  # Nombre de pieces de lego en largeur
    w_px = int(1280/w_nb)  # Nombre de pixels par la largeur de la piece

    # On trouve l'equivalent en pixels de ce que ca represente en hauteur
    w_lego = 7.8
    h_lego = 9.6
    h_px = int(h_lego*w_px/w_lego)

    h_nb = int(960/h_px) #Nombre de pieces de lego en hauteur

    # II.On enleve les pixels "en trop" (reste de la division)
    h_lim = h_nb*h_px
    w_lim = w_nb*w_px

    dat_sub = ii[:h_lim,:w_lim,:]

    tt_prod = dat_sub.transpose([2,0,1])
    tt_pt = tt_prod.reshape(3,h_nb,h_px,(w_nb*w_px)).transpose(0, 1, 3, 2)
    tt_pt2 = tt_pt.reshape(3,h_nb,w_nb,w_px,h_px).transpose(0, 1, 2, 4, 3)

    final = np.apply_over_axes(np.mean, tt_pt2,[3, 4]).reshape(3, h_nb, w_nb).transpose(1, 2, 0)
    final = final.astype(np.uint8)

    exp = Image.fromarray(final, 'RGB')
    exp.show()

    family_color = 'Blue'
    lego_col = pd.read_csv('data/palette.csv', sep=';')#,sep='\t')
    lego_col = lego_col[(lego_col['family_color']==family_color) & (lego_col['Active']==1)]
    res = []
    for i in range(lego_col.shape[0]):
        res.append(tuple(lego_col[['R','G','B']].iloc[i]))

    return exp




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

