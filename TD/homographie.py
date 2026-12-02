
import numpy as np
import matplotlib.pyplot as plt
import cv2


def uprime(u, v, H):
    w = H[2, 0] * u + H[2, 1] * v + H[2, 2]
    return (H[0, 0] * u + H[0, 1] * v + H[0, 2]) / w

def vprime(u, v, H):
    w = H[2, 0] * u + H[2, 1] * v + H[2, 2]
    return (H[1, 0] * u + H[1, 1] * v + H[1, 2]) / w

def lire(I, u, v):
    h, w = I.shape[:2]
    if u < 0 or v < 0 or u > w - 1 or v > h - 1:
        return 0
    u0, v0 = int(u), int(v)
    u1, v1 = min(u0 + 1, w - 1), min(v0 + 1, h - 1)
    du, dv = u - u0, v - v0
    return ((1 - du) * (1 - dv) * I[v0, u0]
            + du * (1 - dv) * I[v0, u1]
            + (1 - du) * dv * I[v1, u0]
            + du * dv * I[v1, u1])

def remplirA(u, v, up, vp):
    A = np.zeros((8, 9))
    # fill A with the 4 points
    for i in range(4):
        A[2*i, 0] = -u[i]
        A[2*i, 1] = -v[i]
        A[2*i, 2] = -1
        A[2*i, 6] = u[i] * up[i]
        A[2*i, 7] = v[i] * up[i]
        A[2*i, 8] = up[i]


        A[2*i+1, 3] = -u[i]
        A[2*i+1, 4] = -v[i]
        A[2*i+1, 5] = -1
        A[2*i+1, 6] = u[i] * vp[i]
        A[2*i+1, 7] = v[i] * vp[i]
        A[2*i+1, 8] = vp[i]

        print(A)
    return A



u = np.array([800, 1070, 1010, 820], dtype=float)
v = np.array([972, 970, 858, 858], dtype=float)

up = np.array([0, 120, 120, 0], dtype=float)
vp = np.array([500, 500, 0, 0], dtype=float)


A = remplirA(u, v, up, vp)

_, S, Vt = np.linalg.svd(A)
H = Vt[-1].reshape(3, 3)
# print(S)
# print(H)

# (u, v, 1) -> (h u', h v', h), then divide by h
uv1 = np.vstack([u, v, np.ones(4)])
prime = H @ uv1
up_check = prime[0] / prime[2]
vp_check = prime[1] / prime[2]

print(up_check)
print(vp_check)


H_inv = np.linalg.inv(H)

# même inverse mapping, sur toute la route visible (cm, même repère que le 40)
# x : gauche -> droite, y : loin (haut) -> proche (bas)
x_min, x_max = -500, 900
y_min, y_max = -2200, 850
cm_par_px = 2

width = int((x_max - x_min) / cm_par_px)
height = int((y_max - y_min) / cm_par_px)
xs = x_min + np.arange(width) * cm_par_px
ys = y_min + np.arange(height) * cm_par_px
uu, vv = np.meshgrid(xs, ys)
sol = H_inv @ np.stack([uu.ravel(), vv.ravel(), np.ones(uu.size)])
us = (sol[0] / sol[2]).reshape(height, width).astype(np.float32)
vs = (sol[1] / sol[2]).reshape(height, width).astype(np.float32)

Iref = plt.imread('frame_ref.png')
Iprime = cv2.remap(Iref, us, vs, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)

plt.imshow(Iprime)
plt.show()