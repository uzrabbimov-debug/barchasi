import json, math, sys
def aylana(rlar, nomlar, m):
    ch=[]
    for r,n in zip(rlar,nomlar):
        p=[[round(r*math.cos(2*math.pi*i/24),3), round(r*math.sin(2*math.pi*i/24),3)] for i in range(25)]
        ch.append({"nuqtalar":p,"nom":n})
    return json.dumps({"tur":"grafik","x":"x, sm","y":"y, sm","x_min":-m,"x_max":m,"y_min":-m,"y_max":m,"qadam_x":1,"qadam_y":1,"chiziqlar":ch},ensure_ascii=False)
print("C1", aylana([1,2,3],["180 V","90 V","60 V"],4))
print("C2", aylana([2,3,6],["270 V","180 V","90 V"],7))
print("C3", aylana([1,2,4],["−360 V","−180 V","−90 V"],5))
