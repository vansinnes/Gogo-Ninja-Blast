class_name StoryKingArt
# Written by tools/story/king.py, together with the sheets. Change the drawings there.
# The king faces left, and so do his hands. The master and the boy face right. Leave faces right.
const SHEETS: Array[String] = [
	"res://art/StoryKing.png",
	"res://art/StoryMaster.png",
	"res://art/StoryClose.png",
]
# name: [sheet, first frame, frames side by side, pivot]. The pivot of Held, Stabbed and Slump is his neck. Put it on GRIP.
# Draw the king, the master, the king's ...Hand and then the master's ...Beard.
# The pivot of the five pictures in StoryClose.png is the top left corner of a screen of 1280 by 720.
const REELS := {
	"Stand": [0, Rect2(0, 0, 916, 492), 1, Vector2(586, 486)],
	"Hold": [0, Rect2(916, 0, 812, 492), 2, Vector2(364, 486)],
	"Drop": [0, Rect2(2540, 0, 824, 492), 1, Vector2(376, 486)],
	"Leave": [0, Rect2(0, 492, 914, 490), 4, Vector2(322, 484)],
	"DrawBack": [0, Rect2(0, 982, 708, 486), 2, Vector2(364, 480)],
	"Thrust": [0, Rect2(1416, 982, 741, 486), 2, Vector2(437, 480)],
	"HoldHand": [0, Rect2(2898, 982, 81, 78), 2, Vector2(364, 442)],
	"DrawBackHand": [0, Rect2(3060, 982, 81, 75), 2, Vector2(364, 442)],
	"ThrustHand": [0, Rect2(3222, 982, 81, 75), 2, Vector2(364, 442)],
	"Slump": [1, Rect2(0, 0, 76, 291), 1, Vector2(40, 95)],
	"Stabbed": [1, Rect2(76, 0, 154, 287), 2, Vector2(77, 93)],
	"Held": [1, Rect2(384, 0, 139, 277), 3, Vector2(70, 79)],
	"Teach": [1, Rect2(801, 0, 96, 276), 1, Vector2(42, 263)],
	"Fall": [1, Rect2(897, 0, 260, 219), 2, Vector2(152, 211)],
	"Boy": [1, Rect2(1417, 0, 171, 183), 2, Vector2(66, 178)],
	"HeldBeard": [1, Rect2(1759, 0, 39, 116), 3, Vector2(9, 40)],
	"StabbedBeard": [1, Rect2(1876, 0, 48, 113), 2, Vector2(10, 45)],
	"SlumpBeard": [1, Rect2(1972, 0, 46, 109), 1, Vector2(12, 39)],
	"Lie": [1, Rect2(0, 291, 271, 91), 1, Vector2(159, 76)],
	"MasterClose": [2, Rect2(0, 0, 1356, 820), 1, Vector2(-4, 40)],
	"MasterCloseSpeak": [2, Rect2(1356, 0, 1356, 820), 1, Vector2(-4, 40)],
	"KingBlack": [2, Rect2(0, 820, 1011, 667), 1, Vector2(-80, -28)],
	"MasterBlack": [2, Rect2(1011, 820, 206, 353), 1, Vector2(-112, -24)],
	"FistBlack": [2, Rect2(1217, 820, 108, 102), 1, Vector2(-175, -81)],
}
# From the king's pivot, for each frame: the neck in his fist, and the tip of his sword.
const GRIP := {"Hold": [Vector2(-334, -408), Vector2(-334, -405)], "DrawBack": [Vector2(-334, -408), Vector2(-334, -408)], "Thrust": [Vector2(-334, -408), Vector2(-334, -408)]}
const TIP := {"Stand": [Vector2(-586, -118)], "Hold": [Vector2(448, -40), Vector2(448, -40)], "DrawBack": [Vector2(-320, -363), Vector2(-310, -367)], "Thrust": [Vector2(-445, -391), Vector2(-449, -391)], "Drop": [Vector2(448, -40)]}
