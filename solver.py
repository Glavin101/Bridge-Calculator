#A rectangular section with base b, height h, and distance from the bottom of the section y
class RectSect: 
    def __init__(self, b, h, y):
        self.b = b
        self.h = h
        self.y = y
        self.area = self.b * self.h
        self.centroid = self.y + self.h/2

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


if __name__ == "__main__":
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
    section_centroid = get_centroid(section)
    section_I = get_section_I(section, section_centroid)
    print(f"Section centroid at: {round(section_centroid, 2)} mm")
    print(f"Section I is: {round(section_I/1E6, 1)}x10^6 mm^4")

    