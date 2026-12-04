import numpy as np

#A rectangular section with base b, height h, and distance from the bottom of the section y
class RectSect: 
    def __init__(self, b, h, y):
        self.b = b
        self.h = h
        self.y = y
        self.area = b * h
        self.centroid = y + h/2
        self.top = y + h

    def d_to_centroid(self, centroid_x):
        return centroid_x - self.centroid
    def get_I(self, centroid_x = -1):
        if centroid_x == -1:
            return self.b * self.h**3 / 12
        return self.b * self.h**3 / 12 + self.area*self.d_to_centroid(centroid_x)**2

def get_centroid(rects):
    total_area = 0
    contribution = 0
    for rect in rects:
        contribution += rect.area * rect.centroid
        total_area += rect.area
    return contribution / total_area

def get_section_I(rects, centroid):
    total_I = 0
    for rect in rects:
        total_I += rect.get_I(centroid)
    return total_I

def get_Q(rects, centroid, y):
    """First moment of area (mm^3) of the part of the section above height y,
    taken about the section's centroidal axis."""
    Q = 0
    for rect in rects:
        # Clip the rectangle to the region at or above y
        bottom = max(rect.y, y)
        if bottom >= rect.top:
            continue  # rectangle is entirely below y
        clipped_h = rect.top - bottom
        part_area = rect.b * clipped_h
        part_centroid = bottom + clipped_h / 2
        Q += part_area * (part_centroid - centroid)
    return abs(Q)

def get_width_at(rects, y):
    """Total width of material at height y (sum of rectangles that span y)."""
    return sum(rect.b for rect in rects if rect.y <= y < rect.top)

def get_tau(rects, centroid, I, V, y, b=None):
    """Shear stress (MPa) at height y from tau = VQ/(Ib).
    V in N, lengths in mm.
    b: width at the cut. Defaults to the section's width at y; pass it
       explicitly for a glue line (see note below)."""
    if b is None:
        b = get_width_at(rects, y)
    if b == 0:
        raise ValueError(f"No material at y = {y}; pass b explicitly")
    return V * get_Q(rects, centroid, y) / (I * b)

def crit_thin_plate(k, E, poisson, t, b):
    return k*np.pi**2*E*t**2/(12*(1-poisson**2)*b**2)

def crit_shear_buckling(E, poisson, t, h, a):
    geometry_factor = (t/h)**2 + (t/a)**2
    return 5*np.pi**2*E*geometry_factor/(12*(1-poisson**2)) 

def validate(rects, tol=1e-6):
    """Check for gaps in y. Returns True if the section is continuous."""
    ok = True
    order = sorted(range(len(rects)), key=lambda k: rects[k].y)
    reach = rects[order[0]].top
    for k in order[1:]:
        r = rects[k]
        if r.y > reach + tol:
            print(f"WARNING: {r.y - reach:.3f} mm gap in y between {reach:.3f} and {r.y:.3f} mm (rect {k})")
            ok = False
        reach = max(reach, r.top)
    return ok

SIGMA_TENS = 30; # Matboard tensile strength in MPa
SIGMA_COMP = 6; # Matboard compressive strength in MPa
TAU_MAT = 4; # Shear strength in MPa
E = 4000; # Young's modulus of the matboard in MPa
POISSON = 0.2; # Poisson's ratio for the matboard in Mpa

# Cement values
TAU_GLUE = 2; # Shear strength of cement (if fully cured) 

if __name__ == "__main__":
    V = 304
    M = 78099
    print("To define a section, enter rectangles in the format [base] [height] [y], with the spaces and no square bracks. Input nothing to finish.")
    print("For example, to add a rectangle with base 1 mm, height 2 mm, and a bottom face 10 mm from the bottom of the section, input \'1 2 10\'")
    print("An input of 0 for base or height will default to 1.27 mm (the thickness of the matboard.)")
    section = []
    while True:
        inp = input()
        if not inp:
            break
        rectangle = [float(v) for v in inp.split()]
        if len(rectangle) != 3:
            print("Invalid section, incorrect parameter count")
            continue
        if rectangle[0] == 0:
            rectangle[0] = 1.27
        if rectangle[1] == 0:
            rectangle[1] = 1.27
        section.append(RectSect(*rectangle))
    if validate(section):
        print("No gaps found in section; LGTM")
    else:
        input()
    section_centroid = get_centroid(section)
    section_I = get_section_I(section, section_centroid)
    section_top = max(rect.top for rect in section)
    max_compressive = M*(section_top - section_centroid)/section_I
    max_tensile = M*(section_centroid)/section_I
    max_tau = get_tau(section, section_centroid, section_I, V, section_centroid)
    print(max_tau)

    print(f"Section centroid: {round(section_centroid, 2)} mm from bottom")
    print(f"Section I: {round(section_I/1E6, 2)}x10^6 mm^4")
    print(f"FOS against tensile yield: {SIGMA_TENS/max_tensile}")
    print(f"FOS against compressive yield: {SIGMA_COMP/max_compressive}")
    print(f"FOS against matboard shear: {TAU_MAT/max_tau}")

    print("\n--------------\n")
    print("Assuming a symmetrical cross-section.")
    web_width = float(input("Distance between webs: "))
    diaphragm_space = float(input("Max diaphragm spacing: "))
    t1 = float(input("Case 1 thickness (in layers): "))
    t2 = float(input("Case 2 thickness (in layers): "))

    section_width = max(rect.b for rect in section)
    case1 = crit_thin_plate(4, E, POISSON, t1*1.27, web_width)
    case2 = crit_thin_plate(0.425, E, POISSON, t2*1.27, (section_width - web_width)/2)
    case3 = crit_thin_plate(6, E, POISSON, 1.27, section_top - section_centroid - 1.27) # conservatively assuming distance is from glue to centroid
    case4 = crit_shear_buckling(E, POISSON, 1.27, section_top - 1.27, diaphragm_space) # conservatively assuming distance is from glue to bottom
    print(f"FOS against Case 1 (central deck) buckling: {case1/max_compressive}")
    print(f"FOS against Case 2 (side of deck) buckling: {case2/max_compressive}")
    print(f"FOS against Case 3 (vertical web) buckling: {case3/max_compressive}")
    print(f"FOS against Case 4 (shear of web) buckling: {case4/max_tau}")

    print("\n--------------\n")
    num_tabs = int(input("Number of glue tabs: "))
    print()
    for _ in range(num_tabs):
        glue_line = float(input("Glue tab y-value: "))
        glue_width = float(input("Glue tab width: "))
        glue_tau = get_tau(section, section_centroid, section_I, V, glue_line, glue_width)
        print(f"FOS against glue shear: {TAU_GLUE/glue_tau}")
        print()
    print("\n--------------\n")





    