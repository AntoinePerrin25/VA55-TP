
import numpy as np
import matplotlib.pyplot as plt

plt.close('all')

# Grille de points
x = np.arange(-0.6, 0.6 + 0.1, 0.2)
y = x.copy()
x, y = np.meshgrid(x, y)

# Paramètres de distorsion
# Dans un cas réel, c'est ce que l'on cherche !
r1 = 0.1
d1 = 0.05

# Génération des points déformés (référence)
# Dans un cas réel, ils sont détectés dans l'image distordue
dx = r1 * (x**2 + y**2) + d1 * (3*x**2 + y**2)
dy = r1 * (x**2 + y**2) + d1 * (x**2 + 3*y**2)

xd = x + dx * np.sign(x)
yd = y + dy * np.sign(y)
print(f"xd = {xd.flatten()}")
print(f"yd = {yd.flatten()}")

# Affichage initial
plt.figure(1)
plt.scatter(xd.flatten(), yd.flatten())
plt.xlim([-1, 1])
plt.ylim([-1, 1])
plt.axis('equal')
plt.ion()
plt.show()

plt.waitforbuttonpress()

# Initialisation des paramètres estimés
r1 = 0.0
d1 = 0.0

error = []

# Estimation itérative
for i in range(300):

    # Coordonnées estimées à partir des coordonnées initiales

    dx = r1 * (x**2 + y**2) + d1 * (3*x**2 + y**2)
    dy = r1 * (x**2 + y**2) + d1 * (x**2 + 3*y**2)

    xc = x + dx * np.sign(x)
    yc = y + dy * np.sign(y)

    # display xc and yc
    plt.figure(1)
    plt.scatter(xc.flatten(), yc.flatten(), c='r', marker='.')
    plt.draw()
    plt.pause(0.0001)

    # Erreur  (98,1)
    xe = (xd - xc).flatten()
    ye = (yd - yc).flatten()
    e = np.concatenate((xe, ye))
   
    print(f"e.shape = {e.shape}", e)

    # Jacobienne du modèle direct (98,2)
    # J = [dx/dr1, dx/dd1, dy/dr1, dy/dd1]
    #     dx = r1 * (x**2 + y**2) + d1 * (3*x**2 + y**2)
    #     dy = r1 * (x**2 + y**2) + d1 * (x**2 + 3*y**2)

    dxdr1 = (x**2 + y**2) * np.sign(x)
    dydr1 = (x**2 + y**2) * np.sign(y)
    dxdd1 = (3*x**2 + y**2) * np.sign(x)
    dydd1 = (x**2 + 3*y**2) * np.sign(y)
    
    Jr1 = np.concatenate((dxdr1.flatten(), dydr1.flatten()))
    Jd1 = np.concatenate((dxdd1.flatten(), dydd1.flatten()))

    J = np.column_stack((Jr1, Jd1))

    print(f"J = {J.shape}", J)

    # Mise à jour des paramètres gauss newtow
    lambda_ = 0.1

    delta = - lambda_ * np.linalg.pinv(J) @ e
    print(f"delta = {delta.shape}", delta)
    r1 = r1 + delta[0]
    d1 = d1 + delta[1]

    # Erreur quadratique (pour affichage) 
    error.append(np.sum(e**2))

    # Affichage des points
    plt.figure(1)
    plt.scatter(xc.flatten(), yc.flatten(), c='r', marker='.')
    plt.draw()
    #plt.pause(0.0001)

    if i == 0:
        plt.waitforbuttonpress()

# Affichage de l'évolution de l'erreur
plt.ioff()
plt.figure(2)
plt.plot(error)
plt.xlabel('Iteration')
plt.ylabel('Sum of squared errors')
plt.grid()
plt.show()

print(f"Estimated r1 = {r1:.6f}")
print(f"Estimated d1 = {d1:.6f}")
