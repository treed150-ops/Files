"""Trace the supplied photo into registered vector artwork. Coordinates are photo pixels."""
from pathlib import Path
import cv2
import numpy as np
from scipy.ndimage import gaussian_filter, binary_fill_holes
from PIL import Image
import xml.etree.ElementTree as ET

HERE = Path(__file__).resolve().parent
N = 1254
rgb = np.asarray(Image.open(HERE / "reference.jpg").convert("RGB"), dtype=np.float32)
r,g,b = [gaussian_filter(c, 1.25) for c in rgb.transpose(2,0,1)]
light = (r+g+b)/3
white = (light > 166) & (r-b < 48)
red = (r > 88) & (r-g > 54) & (r-b > 45)
dark = (light < 95) & (b > r*.86)
y,x = np.indices((N,N))
u = (x-607)/534
v = (y-684)/549
radius = np.hypot(u,v)
theta = np.degrees(np.arctan2(u,-v))

def poly(points):
    a = np.zeros((N,N), np.uint8)
    cv2.fillPoly(a, [np.array(points)], 1)
    return a.astype(bool)

def morph(a, op, width):
    return cv2.morphologyEx(a.astype(np.uint8), op,
                            cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(width,width))).astype(bool)

def close(a, w): return morph(a,cv2.MORPH_CLOSE,w)
def opening(a,w): return morph(a,cv2.MORPH_OPEN,w)
def grow(a,w): return morph(a,cv2.MORPH_DILATE,w)
def erode(a,w): return morph(a,cv2.MORPH_ERODE,w)

def clean(a, min_area=27, inner=14):
    n, labels, stats, _ = cv2.connectedComponentsWithStats(a.astype(np.uint8), connectivity=8)
    good = stats[:,cv2.CC_STAT_AREA] >= min_area
    good[0] = False
    a = good[labels]
    n, labels, stats, _ = cv2.connectedComponentsWithStats((~a).astype(np.uint8), connectivity=8)
    good = stats[:,cv2.CC_STAT_AREA] < inner
    good[0] = False
    return a | good[labels]

def take(a, w=5, area=35):
    return clean(opening(close(a,5),w),area)

def region(points): return poly(points)

# The upper frame widens into the arched school-name plaque.
f = (radius <= 1) & ((radius >= .713) | ((abs(theta) < 53) & (radius >= .676)))
# Hand-masked silhouettes follow the reference and suppress the tree background.
cat = region([(379,298),(402,301),(430,330),(476,341),(534,345),(574,353),(598,371),(640,368),(682,381),(714,370),(739,350),(802,331),(845,322),(864,307),(877,314),(876,339),(862,383),(849,416),(834,437),(824,450),(833,478),(869,477),(906,477),(928,488),(931,503),(916,512),(940,534),(946,551),(932,559),(899,549),(931,582),(937,599),(925,610),(905,605),(875,583),(896,607),(899,618),(885,628),(870,623),(833,593),(814,622),(782,660),(751,681),(726,706),(688,719),(665,704),(642,681),(622,660),(610,683),(596,681),(589,667),(575,689),(581,717),(569,725),(545,716),(516,690),(492,660),(467,629),(456,584),(453,533),(431,506),(422,477),(430,451),(444,433),(418,407),(400,379),(387,348),(378,318)])
ba = region([(237,414),(370,414),(408,451),(405,480),(464,481),(494,607),(507,614),(513,630),(502,679),(291,684),(301,639),(188,639),(184,628),(222,551),(230,487),(220,487)])
diploma = region([(118,819),(124,801),(153,774),(186,755),(207,750),(230,758),(247,778),(269,815),(311,867),(359,924),(405,986),(422,1017),(425,1045),(409,1072),(381,1091),(351,1098),(323,1085),(296,1055),(265,1018),(230,974),(194,931),(156,883),(128,844)])
bow = region([(174,935),(180,910),(197,897),(222,898),(263,906),(281,910),(311,895),(341,890),(358,899),(370,922),(361,941),(339,951),(293,951),(278,1021),(279,1078),(271,1093),(249,1089),(229,1058),(200,1073),(185,1063),(181,1047),(199,994),(185,981),(176,969)])
cap = region([(352,938),(367,927),(628,844),(654,837),(690,848),(906,911),(920,925),(919,943),(901,953),(783,996),(816,1071),(803,1093),(394,1090),(389,1070),(429,996),(362,970),(353,959)])
tassel = region([(644,961),(663,954),(824,913),(846,911),(862,919),(872,937),(872,975),(882,985),(888,1006),(883,1024),(898,1081),(908,1126),(906,1149),(893,1163),(856,1168),(830,1155),(813,1149),(804,1130),(813,1086),(825,1023),(814,1007),(813,990),(827,974),(827,947),(664,989),(645,985),(640,975)])
year = region([(392,1068),(419,1041),(445,1036),(788,1038),(819,1041),(828,1070),(819,1102),(829,1127),(829,1171),(816,1192),(787,1214),(411,1213),(391,1204),(387,1186),(389,1132),(416,1105),(403,1100),(391,1088)])
name_zone = region([(250,744),(263,706),(297,685),(336,672),(399,658),(447,652),(477,663),(501,682),(510,704),(507,731),(497,747),(509,747),(542,722),(588,716),(620,708),(646,716),(671,706),(715,710),(736,686),(760,647),(788,623),(818,615),(845,628),(859,651),(860,682),(850,694),(874,686),(899,697),(925,681),(953,675),(975,680),(990,695),(996,722),(990,737),(1006,742),(1015,760),(1009,790),(991,822),(968,848),(933,863),(904,862),(880,852),(860,863),(831,873),(802,869),(778,871),(755,874),(724,864),(697,898),(674,925),(641,937),(615,933),(597,915),(598,892),(613,868),(592,870),(567,863),(548,874),(519,879),(483,877),(457,899),(423,913),(380,920),(347,911),(311,924),(282,916),(262,899),(250,875),(255,849),(279,818),(306,805),(276,798),(257,780)])

# Trace the photographed letter faces instead of replacing the reference typefaces.
name = take(white & erode(name_zone,19),6,2100)
school = take(dark & (radius > .81) & (radius < .981) & (abs(theta) < 52.5) & (y > 152),5,35)
class_face = take((light > 168) & (r-b < 45) & (x >= 480) & (x <= 766) & (y >= 962) & (y <= 1049),4,175)
# Diploma and cap borders are constrained to their own silhouettes.
cap_inset = erode(cap,19)
diploma_navy = take(dark & erode(diploma,12),5,76)
# Capture characteristic facial markings in the photograph and recreate the clear outer keyline.
cat_inset = erode(cat,15)
fur = region([(450,357),(530,365),(580,388),(623,381),(673,391),(707,412),(721,444),
              (705,454),(681,431),(647,422),(614,422),(594,441),(556,459),(527,475),
              (535,481),(527,503),(525,522),(530,549),(550,573),(543,593),(557,615),
              (558,646),(564,683),(533,654),(504,619),(486,585),(472,531),(471,498),
              (488,459),(533,412),(501,396)])
cat_gray = take((light > 91) & (light < 206) & (r-b < 50) & cat_inset,7,77)
cat_gray |= take((light>94) & fur & cat_inset,5,160)
cat_white = take((light > 162) & cat_inset & (r-b < 48) & ~cat_gray,5,57)
teeth = region([(715,550),(735,549),(731,571),(722,588),(719,565)]) | region([
    (742,550),(770,548),(784,555),(773,578),(769,560),(762,562),(754,558),(745,564)
]) | region([(796,557),(805,554),(801,573),(792,585)]) | region([
    (704,604),(716,627),(737,628),(749,599),(750,630),(742,640),(702,634),(693,626)
])
cat_white |= teeth & cat_inset
cat_red = take(red & cat_inset,6,55)
ba_inset = erode(ba,15)
ba_red = take(red & ba_inset,5,46)
ba_red |= region([(221,551),(230,549),(216,579),(206,580)]) & ba_inset
ba_face = take(dark & erode(ba,29),6,104)
# Regularize the cap edge into a continuous band, with the name and tassel layered over it.
cap_trim = poly([(363,943),(651,850),(914,925),(913,936),(652,860),(367,953)]) | poly([(363,944),(505,989),(501,999),(363,954)]) | poly([(770,983),(913,925),(916,936),(772,994)])
year_face = take(white & erode(year,28) & (y > 1051) & (y < 1192),6,140)
tassel_red = take(red & erode(tassel,17),5,49)
for end in [(831,1134),(850,1141),(871,1140)]:
    cv2.line(tassel_red.view(np.uint8),(846,1025),end,0,6,cv2.LINE_8)
cv2.ellipse(tassel_red.view(np.uint8),(846,1002),(17,18),0,0,360,1,-1)

shapes = {
    "Frame":f, "Frame_Navy":(radius>=.803)&(radius<=.901)&(abs(theta)>52),
    "Frame_Red":(radius>=.797)&(radius<=.819)&(abs(theta)>52),
    "School":school, "School_Red": (radius>.755)&(radius<.777)&(abs(theta)<29.2),
    "Bobcat":cat, "Bobcat_Navy":cat_inset, "Bobcat_White":cat_white,
    "Bobcat_Gray":cat_gray, "Bobcat_Red":cat_red,
    "BA":ba, "BA_Red":ba_red, "BA_Navy":ba_face,
    "Diploma":diploma, "Diploma_Navy":diploma_navy,
    "Bow":bow, "Bow_Navy":erode(bow,16), "Bow_Red":take(red & erode(bow,17),7,95),
    "Cap":cap, "Cap_Navy":cap_inset, "Cap_Red":cap_trim & erode(cap,10),
    "Tassel":tassel, "Tassel_Navy":erode(tassel,10),
    "Tassel_Red":tassel_red,
    "Name_Face":name,
    "Year_Face":year_face,
    "Class_Face":class_face,
}

def path(mask):
    # Half-pixel smoothing suppresses raster stair steps before polygon simplification.
    mask = (gaussian_filter(mask.astype(np.float32), 2.1) >= .5).astype(np.uint8)
    contours,_ = cv2.findContours(mask,cv2.RETR_LIST,cv2.CHAIN_APPROX_SIMPLE)
    result=[]
    for contour in contours:
        if abs(cv2.contourArea(contour)) < 11:
            continue
        points=cv2.approxPolyDP(contour,.78,True).reshape(-1,2)
        if len(points) >= 3:
            result.append("M"+" L".join(f"{x},{y}" for x,y in points)+" Z")
    return " ".join(result)

svg = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", viewBox="0 0 1254 1254")
for label, mask in shapes.items():
    ET.SubElement(svg,"path", {"id":label, "d":path(mask), "fill-rule":"evenodd"})
ET.indent(svg)
(HERE / "traced_paths.svg").write_text(ET.tostring(svg, encoding="unicode"))
