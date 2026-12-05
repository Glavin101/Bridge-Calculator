import matplotlib.pyplot as plt
import numpy as np

# Matboard values
l = 1200 # Beam Length
n = 1200 # increment
x = np.linspace(0, l, n + 1) # All x-axis locations

x_train = np.array([52, 228, 392, 568, 732, 908]) # axle positions from rear of train [mm]
train_len = 960 # length of train [mm]

step = 1; # step size
starts = np.arange(-train_len, l + 1, step) # train start locations
n_train = len(starts)

sfd_i = np.zeros((n_train, n + 1)) # SFD for each train location
bmd_i = np.zeros((n_train, n + 1)) # BMD for each train location

# Calcualte max shear force and bending moment
def calc_envelope(x_train, p_train):

  for i in range(n_train):
    # start location of train
    start = starts[i]
    axles = start + x_train
    valid = (axles >= 0) & (axles <= l)
    axles = axles[valid]
    loads = p_train[valid] # The location of all the train applied loads

    # sum of moments at A
    rxn_b = np.sum(loads * axles) / l
    # sum of Fy
    rxn_a = np.sum(loads) - rxn_b

    # construct applied loads w(x)
    w = np.zeros(n + 1)
    w[0] += rxn_a
    w[n] += rxn_b
    for j in range(len(axles)):
      w[axles[j]] -= loads[j]

    # sfd = integral(w)
    sfd_i[i] = np.cumsum(w) # Sum of all the forces from the left up to the point

    # bmd = integral(sfd)
    bmd_i[i, 1:] = np.cumsum(sfd_i[i, :-1]) # Sum of all the bending moment from the left up to the point

  sfd = np.max(np.abs(sfd_i), axis = 0) # Max possible shear value at each point
  bmd = np.max(bmd_i, axis = 0) # Max possible bending moment value at each point
  return sfd, bmd

def calc_both_directions(x_train, p_train):
  # left to right
  sfd_lr, bmd_lr = calc_envelope(x_train, p_train)

  # right to left
  x_train_rev = train_len - x_train[::-1]
  p_train_rev = p_train[::-1]
  sfd_rl, bmd_rl = calc_envelope(x_train_rev,p_train_rev)

  # Max of both situations
  sfd = np.maximum(sfd_lr, sfd_rl)
  bmd = np.maximum(bmd_lr, bmd_rl)

  print(f"Max shear force: {np.max(sfd)} N at x = {np.argmax(sfd)} mm\nMax bending moment: {np.max(bmd)} Nmm at x = {np.argmax(bmd)} mm")
  return sfd, bmd

def draw_envelope(x_train, p_train):
  sfd, bmd = calc_both_directions(x_train, p_train)
  if p_train.all() == p_train_1.all():
    plt.figure("SFD and BMD for load case 1")
  else:
    plt.figure("SFD and BMD for load case 2")

  # Plotting SFD
  plt.subplot(2, 1, 1)
  plt.plot(x, sfd)
  i = np.argmax(sfd)
  plt.plot(x[i], sfd[i], "ro")
  plt.text(x[i], sfd[i], f"({x[i]:.0f}, {sfd[i]:.0f})", color = 'r')
  plt.ylabel("Shear force [N]")
  plt.title("Shear Force Diagram")

  # Plotting BMD
  plt.subplot(2, 1, 2)
  plt.plot(x, bmd)
  i = np.argmax(bmd)
  plt.plot(x[i], bmd[i], "ro")
  plt.text(x[i], bmd[i], f"({x[i]:.0f}, {bmd[i]:.0f})", color = 'r')
  plt.ylabel("Bending moment [Nmm]")
  plt.xlabel("location x [mm]")
  plt.title("Bending Moment Diagram")

  # Display the figures
  plt.subplots_adjust(wspace=0.4, hspace=0.5)
  plt.show()

load_case = input("Choose a load case (1 (Load Case 1) or 2 (Load Case 2 Base Case) or 3 (Load Case 2 cont'd)): ")
p_train_1 = np.array([400/6, 400/6, 400/6, 400/6, 400/6, 400/6]) # load force per axle [N] for load case 1
p_train_2 = np.array([67.5, 67.5, 67.5, 67.5, 91, 91])
if load_case == "1":
  draw_envelope(x_train, p_train_1)
elif load_case == "2":
  draw_envelope(x_train, p_train_2)
else:
  f = float(input("Input weight of lightest freight car divided by 2: ")) # Weight in each light freight car wheel
  p_train_3 = np.array([1.1 * f, 1.1 * f, f, f, 1.35 * f, 1.35 * f])
  draw_envelope(x_train, p_train_3)
