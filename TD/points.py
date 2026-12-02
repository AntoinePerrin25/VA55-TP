
import numpy as np
import matplotlib.pyplot as plt
import cv2


#####@ IMAGES
# Iref = load image frame_ref.png
Iref = plt.imread('a.png')

# I = load from video at 3min55
video = cv2.VideoCapture('VA55_TD_Homographie.mp4')
video.set(cv2.CAP_PROP_POS_MSEC, (3 * 60 + 55) * 1000)
ok, frame = video.read()
video.release()
if not ok:
    raise RuntimeError('failed to read frame at 3min55')
I = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)


##### Select 4 points in Iref and I
def select_points(image, n, title):
    fig, ax = plt.subplots()
    ax.imshow(image)
    ax.set_title(f'{title} — {n} clics gauche')
    pts = []

    def onclick(event):
        if event.inaxes != ax or event.button != 1 or len(pts) >= n:
            return
        pts.append((event.xdata, event.ydata))
        ax.plot(event.xdata, event.ydata, 'r+', markersize=12)
        ax.text(event.xdata + 4, event.ydata, str(len(pts)), color='yellow')
        print(f'  {len(pts)}/{n}: ({event.xdata:.1f}, {event.ydata:.1f})')
        fig.canvas.draw_idle()

    fig.canvas.mpl_connect('button_press_event', onclick)
    print(title)
    while len(pts) < n:
        plt.waitforbuttonpress()
    plt.close(fig)
    pts = np.asarray(pts, dtype=float)
    return pts[:, 0], pts[:, 1]

# (u, v) on Iref, (u', v') on I — same order
u, v = select_points(Iref, 4, 'Iref (u, v)')
up, vp = select_points(I, 4, "I (u', v')")

def _fmt(name, a):
    return f"{name} = np.array([{', '.join(f'{x:.1f}' for x in a)}])"

block = '\n'.join([_fmt('u', u), _fmt('v', v), _fmt('up', up), _fmt('vp', vp)])
print(block)
with open('points_homographie.py', 'w') as f:
    f.write('import numpy as np\n\n' + block + '\n')
