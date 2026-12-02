import numpy as np

## convolution 2D
def conv2(image, filtre):
    n, m = image.shape
    out = np.zeros((n - 2, m - 2))
    for i in range(1, n - 1):
        for j in range(1, m - 1):
            voisinage = image[i - 1:i + 2, j - 1:j + 2]
            out[i - 1, j - 1] = np.sum(voisinage * filtre)
    return out


img1 = np.array([
    [40, 43, 47, 53, 61, 70, 81],
    [44, 47, 52, 58, 67, 76, 88],
    [48, 52, 58, 65, 74, 84, 96],
    [54, 58, 64, 72, 82, 92, 105],
    [60, 65, 72, 80, 90, 102, 115],
    [68, 73, 81, 90, 100, 112, 126],
    [76, 82, 90, 100, 111, 124, 138]
])

img2 = np.array([
    [36, 36, 38, 41, 45, 52, 60],
    [37, 37, 40, 44, 49, 56, 64],
    [39, 40, 43, 47, 53, 61, 70],
    [42, 44, 47, 52, 58, 67, 76],
    [45, 48, 52, 58, 65, 74, 84],
    [50, 53, 58, 64, 72, 81, 92],
    [57, 60, 65, 72, 81, 90, 102]
])

filtre_Sx = 1/8 * np.array([
    [-1, 0, 1],
    [-2, 0, 2],
    [-1, 0, 1]
])

filtre_Sy = 1/8 * np.array([
    [-1, -2, -1],
    [0, 0, 0],
    [1, 2, 1]
])

# poids = np.eye(25)
poids = np.diag([
    1, 2, 3, 2, 1,
    2, 0, 6, 4, 2,
    3, 6, 1, 6, 3,
    2, 4, 6, 4, 2,
    1, 2, 3, 2, 1,
])

Iu = conv2(img1, filtre_Sx)
Iv = conv2(img1, filtre_Sy)

print(Iu)
print("--------------------------------")
print(Iv)

It = (img2 - img1)[1:-1, 1:-1]
print("--------------------------------")
print(It)

# A x = b,  x = (wu, wv),  b = -It
A = np.column_stack((Iu.ravel(), Iv.ravel()))
b = -It.ravel()


# wu, wv = np.linalg.lstsq(A, b)[0]
W = np.linalg.inv(A.transpose() @ poids @ A ) @ A.transpose() @ poids @ b

print("--------------------------------")
#print(wu, wv)
print(W)

# .
C = A.T @ A
valeurs_propres, vecteurs_propres = np.linalg.eig(C)
print("--------------------------------")
print(valeurs_propres)

# 
