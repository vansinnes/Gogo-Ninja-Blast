class_name StoryFighterArt

# Made by tools/story/fighters.py with art/StoryHero.png and art/StorySoldier.png. Change the poses there.
# Reel: first frame, number of frames side by side, and the ground between the feet, in pixels of the frame.
# The middle is meant instead for Flip and Arc. Everybody faces right, about 300 pixels tall.
const HERO_SHEET := "res://art/StoryHero.png"
const SOLDIER_SHEET := "res://art/StorySoldier.png"
const HERO := {
	"Run": [Rect2(0, 1784, 334, 371), 12, Vector2(167, 359)],
	"Leap": [Rect2(0, 1411, 278, 373), 2, Vector2(153, 392)],
	"Kick": [Rect2(942, 1411, 340, 356), 2, Vector2(142, 390)],
	"Stand": [Rect2(2224, 1411, 437, 352), 1, Vector2(315, 345)],
	"StandBack": [Rect2(3510, 0, 515, 401), 1, Vector2(156, 391)],
	"Charge": [Rect2(0, 2155, 532, 352), 6, Vector2(355, 337)],
	"Slash1": [Rect2(1752, 0, 586, 650), 3, Vector2(189, 601)],
	"Slash2": [Rect2(0, 764, 692, 647), 3, Vector2(301, 625)],
	"Slash3": [Rect2(0, 2507, 782, 344), 3, Vector2(349, 329)],
	"Flip": [Rect2(860, 2851, 336, 240), 1, Vector2(168, 120)],
	"Lock": [Rect2(2076, 764, 358, 544), 2, Vector2(175, 527)],
	"Reach": [Rect2(2661, 1411, 581, 341), 2, Vector2(348, 334)],
	"Pierced": [Rect2(2792, 764, 378, 419), 3, Vector2(229, 364)],
	"Knees": [Rect2(3192, 2155, 311, 335), 2, Vector2(193, 294)],
	"Fall": [Rect2(0, 2851, 430, 282), 2, Vector2(210, 219)],
	"Lie": [Rect2(1196, 2851, 462, 223), 1, Vector2(246, 164)],
	"LieTwitch": [Rect2(1658, 2851, 480, 223), 1, Vector2(246, 164)],
	"PushUp": [Rect2(2661, 2507, 395, 314), 3, Vector2(231, 257)],
	"Kneel": [Rect2(2346, 2507, 315, 331), 1, Vector2(185, 294)],
	"Rise": [Rect2(1622, 1411, 301, 356), 2, Vector2(190, 327)],
	"Vow": [Rect2(556, 1411, 386, 367), 1, Vector2(279, 360)],
	"Arc": [Rect2(0, 0, 584, 764), 3, Vector2(202, 382)],
}
# Where his scarf is tied in each frame, from the pivot.
const HERO_KNOT := {
	"Run": [Vector2(8.4, -281.9), Vector2(8.4, -274.6), Vector2(8.4, -275.2), Vector2(8.4, -283.0), Vector2(8.4, -290.4), Vector2(8.4, -289.8), Vector2(8.4, -281.9), Vector2(8.4, -274.6), Vector2(8.4, -275.2), Vector2(8.4, -283.0), Vector2(8.4, -290.4), Vector2(8.4, -289.8)],
	"Leap": [Vector2(0.7, -298.8), Vector2(-26.2, -307.7)],
	"Kick": [Vector2(-61.4, -292.2), Vector2(-84.5, -271.7)],
	"Stand": [Vector2(-22.8, -265.8)],
	"StandBack": [Vector2(36.0, -276.0)],
	"Charge": [Vector2(33.3, -270.3), Vector2(33.3, -263.5), Vector2(33.3, -278.7), Vector2(33.3, -270.3), Vector2(33.3, -263.5), Vector2(33.3, -278.7)],
	"Slash1": [Vector2(-56.9, -267.0), Vector2(24.5, -254.7), Vector2(57.3, -234.9)],
	"Slash2": [Vector2(15.5, -235.4), Vector2(4.9, -262.6), Vector2(-28.9, -279.0)],
	"Slash3": [Vector2(-22.8, -249.8), Vector2(40.3, -234.1), Vector2(51.5, -227.4)],
	"Flip": [Vector2(63.6, -52.7)],
	"Lock": [Vector2(0.3, -250.1), Vector2(-15.5, -242.7)],
	"Reach": [Vector2(46.9, -257.2), Vector2(69.7, -245.0)],
	"Pierced": [Vector2(-40.0, -259.9), Vector2(-43.7, -239.7), Vector2(-45.9, -218.8)],
	"Knees": [Vector2(-30.8, -205.8), Vector2(4.5, -188.4)],
	"Fall": [Vector2(53.5, -163.2), Vector2(71.9, -100.0)],
	"Lie": [Vector2(78.7, -65.9)],
	"LieTwitch": [Vector2(78.7, -65.9)],
	"PushUp": [Vector2(50.0, -120.6), Vector2(7.2, -168.6), Vector2(1.0, -188.4)],
	"Kneel": [Vector2(-19.6, -202.5)],
	"Rise": [Vector2(3.5, -219.4), Vector2(-11.3, -254.8)],
	"Vow": [Vector2(-33.9, -274.7)],
}
const SOLDIER := {
	"Idle": [Rect2(0, 1484, 463, 384), 4, Vector2(172, 378)],
	"Run": [Rect2(0, 570, 388, 518), 8, Vector2(179, 509)],
	"Ready": [Rect2(2706, 0, 431, 527), 2, Vector2(259, 521)],
	"Strike": [Rect2(972, 0, 578, 561), 3, Vector2(152, 552)],
	"Lunge": [Rect2(1852, 1484, 609, 363), 2, Vector2(183, 356)],
	"Hit": [Rect2(0, 0, 486, 570), 2, Vector2(265, 568)],
	"Walk": [Rect2(0, 1088, 452, 396), 8, Vector2(170, 388)],
	"Down": [Rect2(3568, 0, 480, 212), 1, Vector2(301, 147)],
}
# Close-ups that fill the screen, 1280 by 720, in pairs. Made by tools/story/faces.py.
const FACE_SHEET := "res://art/StoryFace.png"
const FACE := {
	"FaceCalm": [Rect2(0, 0, 1280, 720), 1, Vector2(640, 360)],
	"FaceScream": [Rect2(1284, 0, 1280, 720), 1, Vector2(640, 360)],
	"EyeClosed": [Rect2(0, 724, 1280, 720), 1, Vector2(640, 360)],
	"EyeHalf": [Rect2(1284, 724, 1280, 720), 1, Vector2(640, 360)],
	"EyeOpen": [Rect2(0, 1448, 1280, 720), 1, Vector2(640, 360)],
	"EyeBurn": [Rect2(1284, 1448, 1280, 720), 1, Vector2(640, 360)],
}
