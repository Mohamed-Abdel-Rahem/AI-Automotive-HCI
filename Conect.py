import mediapipe as mp

import cv2

from dollarpy import Recognizer, Template, Point

import numpy as np

import os

import time

import socket

import threading



BASE_DIR = os.path.dirname(os.path.abspath(__file__))

ASSET_DIR = os.path.join(BASE_DIR, "Car phaseII")



def asset_path(filename):

    return os.path.join(ASSET_DIR, filename)



mp_pose = mp.solutions.pose

pose = mp_pose.Pose(min_detection_confidence=0.5, min_tracking_confidence=0.5)

mp_drawing = mp.solutions.drawing_utils



GESTURE_SERVER_HOST = "127.0.0.1"

GESTURE_SERVER_PORT = 9000



Down = Template('Down' , [

Point(172, 218, 1),

Point(178, 233, 1),

Point(155, 259, 1),

Point(161, 224, 1),

Point(177, 215, 1),

Point(183, 229, 1),

Point(160, 253, 1),

Point(166, 221, 1),

Point(178, 216, 1),

Point(184, 230, 1),

Point(162, 255, 1),

Point(167, 222, 1),

Point(178, 217, 1),

Point(184, 230, 1),

Point(163, 255, 1),

Point(168, 223, 1),

Point(177, 218, 1),

Point(183, 232, 1),

Point(163, 256, 1),

Point(166, 224, 1),

Point(177, 220, 1),

Point(184, 233, 1),

Point(164, 257, 1),

Point(166, 225, 1),

Point(177, 221, 1),

Point(183, 234, 1),

Point(163, 259, 1),

Point(166, 226, 1),

Point(176, 225, 1),

Point(182, 237, 1),

Point(162, 262, 1),

Point(166, 230, 1),

Point(175, 227, 1),

Point(181, 239, 1),

Point(162, 264, 1),

Point(165, 232, 1),

Point(175, 229, 1),

Point(181, 240, 1),

Point(161, 266, 1),

Point(165, 234, 1),

Point(175, 229, 1),

Point(180, 241, 1),

Point(161, 267, 1),

Point(165, 235, 1),

Point(175, 231, 1),

Point(180, 241, 1),

Point(161, 268, 1),

Point(165, 235, 1),

Point(175, 232, 1),

Point(180, 242, 1),

Point(160, 269, 1),

Point(165, 236, 1),

Point(174, 233, 1),

Point(179, 243, 1),

Point(159, 271, 1),

Point(165, 237, 1),

Point(174, 235, 1),

Point(178, 245, 1),

Point(157, 274, 1),

Point(164, 240, 1),

Point(172, 237, 1),

Point(176, 247, 1),

Point(155, 277, 1),

Point(161, 243, 1),

Point(170, 240, 1),

Point(174, 250, 1),

Point(153, 280, 1),

Point(159, 246, 1),

Point(170, 241, 1),

Point(173, 251, 1),

Point(153, 281, 1),

Point(158, 248, 1),

Point(169, 243, 1),

Point(173, 253, 1),

Point(152, 283, 1),

Point(158, 250, 1),

Point(169, 244, 1),

Point(172, 254, 1),

Point(151, 284, 1),

Point(157, 251, 1),

Point(168, 245, 1),

Point(172, 255, 1),

Point(151, 285, 1),

Point(157, 251, 1),

Point(168, 246, 1),

Point(171, 257, 1),

Point(151, 286, 1),

Point(156, 252, 1),

Point(168, 247, 1),

Point(171, 258, 1),

Point(151, 287, 1),

Point(156, 253, 1),

Point(167, 249, 1),

Point(171, 259, 1),

Point(150, 289, 1),

Point(156, 255, 1),

Point(167, 251, 1),

Point(170, 261, 1),

Point(150, 291, 1),

Point(156, 259, 1),

Point(166, 254, 1),

Point(169, 264, 1),

Point(150, 294, 1),

Point(156, 263, 1),

Point(166, 255, 1),

Point(169, 266, 1),

Point(150, 295, 1),

Point(156, 264, 1),

Point(165, 258, 1),

Point(168, 269, 1),

Point(150, 298, 1),

Point(156, 267, 1),

Point(163, 260, 1),

Point(165, 271, 1),

Point(149, 299, 1),

Point(156, 270, 1),

Point(162, 262, 1),

Point(165, 274, 1),

Point(149, 303, 1),

Point(155, 273, 1),

Point(161, 264, 1),

Point(164, 275, 1),

Point(149, 304, 1),

Point(155, 275, 1),

Point(160, 266, 1),

Point(163, 277, 1),

Point(149, 306, 1),

Point(154, 277, 1),

Point(158, 267, 1),

Point(162, 278, 1),

Point(148, 308, 1),

Point(153, 279, 1),

Point(157, 268, 1),

Point(160, 279, 1),

Point(148, 309, 1),

Point(152, 280, 1),

Point(156, 269, 1),

Point(159, 279, 1),

Point(148, 309, 1),

Point(152, 281, 1),

Point(156, 269, 1),

Point(159, 280, 1),

Point(147, 310, 1),

Point(151, 281, 1),

Point(155, 271, 1),

Point(158, 281, 1),

Point(147, 312, 1),

Point(151, 283, 1),

Point(154, 274, 1),

Point(157, 284, 1),

Point(146, 315, 1),

Point(150, 286, 1),

Point(154, 277, 1),

Point(157, 287, 1),

Point(146, 317, 1),

Point(150, 289, 1),

Point(153, 281, 1),

Point(156, 290, 1),

Point(146, 320, 1),

Point(150, 292, 1),

Point(152, 285, 1),

Point(155, 293, 1),

Point(146, 323, 1),

Point(150, 297, 1),

Point(151, 287, 1),

Point(153, 294, 1),

Point(146, 325, 1),

Point(150, 300, 1),

Point(149, 288, 1),

Point(151, 295, 1),

Point(145, 327, 1),

Point(149, 302, 1),

Point(148, 290, 1),

Point(150, 296, 1),

Point(145, 328, 1),

Point(148, 304, 1),

Point(146, 294, 1),

Point(149, 299, 1),

Point(144, 330, 1),

Point(147, 306, 1),

Point(146, 296, 1),

Point(148, 300, 1),

Point(144, 331, 1),

Point(146, 308, 1),

Point(145, 297, 1),

Point(148, 301, 1),

Point(144, 333, 1),

Point(145, 309, 1),

Point(145, 298, 1),

Point(148, 302, 1),

Point(144, 334, 1),

Point(145, 309, 1),

Point(144, 298, 1),

Point(147, 303, 1),

Point(143, 335, 1),

Point(144, 310, 1),

Point(143, 300, 1),

Point(146, 304, 1),

Point(141, 335, 1),

Point(142, 312, 1),

Point(142, 300, 1),

Point(145, 304, 1),

Point(140, 335, 1),

Point(140, 312, 1),

Point(141, 300, 1),

Point(144, 304, 1),

Point(139, 335, 1),

Point(140, 312, 1),

Point(141, 299, 1),

Point(144, 304, 1),

Point(139, 336, 1),

Point(139, 312, 1),

Point(141, 299, 1),

Point(144, 304, 1),

Point(139, 335, 1),

Point(139, 311, 1),

Point(141, 299, 1),

Point(144, 304, 1),

Point(140, 337, 1),

Point(139, 312, 1),

])

Down_1 = Template('Down_1' , [

Point(162, 180, 1),

Point(167, 193, 1),

Point(140, 237, 1),

Point(147, 188, 1),

Point(164, 176, 1),

Point(170, 199, 1),

Point(139, 237, 1),

Point(147, 185, 1),

Point(166, 177, 1),

Point(174, 206, 1),

Point(140, 241, 1),

Point(148, 187, 1),

Point(168, 177, 1),

Point(177, 203, 1),

Point(141, 243, 1),

Point(149, 188, 1),

Point(167, 179, 1),

Point(176, 202, 1),

Point(142, 241, 1),

Point(149, 187, 1),

Point(166, 181, 1),

Point(174, 205, 1),

Point(141, 244, 1),

Point(148, 189, 1),

Point(166, 183, 1),

Point(174, 206, 1),

Point(141, 247, 1),

Point(148, 194, 1),

Point(165, 183, 1),

Point(174, 207, 1),

Point(141, 249, 1),

Point(147, 197, 1),

Point(165, 183, 1),

Point(165, 210, 1),

Point(139, 253, 1),

Point(144, 200, 1),

Point(162, 184, 1),

Point(155, 213, 1),

Point(135, 255, 1),

Point(139, 203, 1),

Point(160, 184, 1),

Point(150, 215, 1),

Point(131, 255, 1),

Point(134, 204, 1),

Point(160, 185, 1),

Point(152, 215, 1),

Point(132, 256, 1),

Point(135, 205, 1),

Point(159, 187, 1),

Point(151, 216, 1),

Point(132, 258, 1),

Point(135, 211, 1),

Point(155, 194, 1),

Point(146, 225, 1),

Point(129, 260, 1),

Point(129, 225, 1),

Point(133, 219, 1),

Point(138, 234, 1),

Point(124, 269, 1),

Point(121, 237, 1),

Point(138, 217, 1),

Point(139, 236, 1),

Point(124, 270, 1),

Point(122, 238, 1),

Point(145, 216, 1),

Point(159, 233, 1),

Point(131, 269, 1),

Point(123, 233, 1),

Point(146, 213, 1),

Point(160, 232, 1),

Point(131, 271, 1),

Point(123, 232, 1),

Point(144, 218, 1),

Point(145, 243, 1),

Point(126, 279, 1),

Point(117, 239, 1),

Point(140, 221, 1),

Point(135, 247, 1),

Point(122, 281, 1),

Point(105, 243, 1),

Point(140, 223, 1),

Point(135, 250, 1),

Point(123, 284, 1),

Point(109, 245, 1),

Point(140, 227, 1),

Point(137, 254, 1),

Point(123, 288, 1),

Point(112, 247, 1),

Point(141, 228, 1),

Point(138, 259, 1),

Point(128, 289, 1),

Point(113, 250, 1),

Point(139, 229, 1),

Point(139, 261, 1),

Point(129, 289, 1),

Point(114, 251, 1),

Point(132, 230, 1),

Point(133, 261, 1),

Point(126, 290, 1),

Point(103, 253, 1),

Point(129, 250, 1),

Point(135, 264, 1),

Point(127, 292, 1),

Point(107, 265, 1),

Point(130, 243, 1),

Point(135, 264, 1),

Point(130, 291, 1),

Point(108, 261, 1),

Point(131, 242, 1),

Point(135, 263, 1),

Point(131, 300, 1),

Point(109, 261, 1),

Point(135, 244, 1),

Point(138, 264, 1),

Point(133, 303, 1),

Point(110, 262, 1),

Point(138, 245, 1),

Point(140, 263, 1),

Point(135, 303, 1),

Point(122, 264, 1),

Point(135, 257, 1),

Point(140, 268, 1),

Point(137, 302, 1),

Point(125, 270, 1),

Point(141, 253, 1),

Point(144, 267, 1),

Point(141, 302, 1),

Point(131, 269, 1),

Point(144, 251, 1),

Point(157, 266, 1),

Point(145, 302, 1),

Point(135, 269, 1),

Point(144, 257, 1),

Point(156, 268, 1),

Point(147, 303, 1),

Point(138, 274, 1),

Point(145, 255, 1),

Point(155, 267, 1),

Point(147, 303, 1),

Point(137, 273, 1),

Point(146, 254, 1),

Point(155, 267, 1),

Point(148, 303, 1),

Point(137, 272, 1),

Point(146, 256, 1),

Point(155, 268, 1),

Point(148, 306, 1),

Point(136, 271, 1),

Point(144, 256, 1),

Point(155, 268, 1),

Point(148, 306, 1),

Point(136, 272, 1),

Point(145, 256, 1),

Point(155, 268, 1),

Point(149, 306, 1),

Point(137, 272, 1),

Point(146, 259, 1),

Point(155, 270, 1),

Point(150, 306, 1),

Point(140, 273, 1),

Point(146, 262, 1),

Point(155, 272, 1),

Point(150, 306, 1),

Point(142, 275, 1),

Point(138, 263, 1),

Point(152, 272, 1),

Point(146, 308, 1),

Point(138, 289, 1),

Point(140, 363, 1),

Point(156, 317, 1),

Point(150, 366, 1),

Point(141, 375, 1),

Point(141, 325, 1),

Point(159, 311, 1),

Point(152, 364, 1),

Point(143, 369, 1),

Point(143, 309, 1),

Point(157, 303, 1),

Point(151, 350, 1),

Point(143, 346, 1),

Point(143, 312, 1),

Point(158, 306, 1),

Point(153, 357, 1),

Point(145, 363, 1),

Point(145, 345, 1),

Point(159, 307, 1),

Point(155, 358, 1),

Point(146, 362, 1),

Point(150, 352, 1),

Point(160, 309, 1),

Point(159, 359, 1),

Point(151, 364, 1),

Point(158, 375, 1),

Point(166, 367, 1),

Point(165, 374, 1),

Point(158, 386, 1),

Point(142, 309, 1),

Point(153, 330, 1),

Point(152, 364, 1),

Point(145, 368, 1),

Point(143, 310, 1),

Point(151, 327, 1),

Point(151, 360, 1),

Point(144, 361, 1),

Point(132, 293, 1),

Point(143, 309, 1),

Point(143, 347, 1),

Point(135, 334, 1),

Point(129, 293, 1),

Point(143, 318, 1),

Point(141, 345, 1),

Point(133, 334, 1),

Point(127, 311, 1),

Point(127, 308, 1),

Point(136, 345, 1),

Point(127, 334, 1),

Point(128, 307, 1),

Point(132, 307, 1),

Point(138, 347, 1),

Point(129, 340, 1),

Point(129, 306, 1),

Point(134, 306, 1),

Point(138, 350, 1),

Point(130, 346, 1),

Point(132, 355, 1),

Point(140, 353, 1),

Point(140, 364, 1),

Point(130, 369, 1),

Point(136, 353, 1),

Point(145, 352, 1),

Point(144, 363, 1),

Point(133, 367, 1),

Point(135, 347, 1),

Point(145, 346, 1),

Point(143, 362, 1),

Point(132, 364, 1),

Point(134, 346, 1),

Point(144, 345, 1),

Point(142, 361, 1),

Point(131, 362, 1),

Point(127, 340, 1),

Point(128, 310, 1),

Point(136, 349, 1),

Point(125, 349, 1),

Point(123, 338, 1),

Point(122, 301, 1),

Point(134, 348, 1),

Point(122, 349, 1),

Point(121, 337, 1),

Point(121, 299, 1),

Point(133, 346, 1),

Point(120, 346, 1),

Point(122, 338, 1),

Point(121, 298, 1),

Point(133, 346, 1),

Point(121, 347, 1),

Point(119, 329, 1),

Point(122, 297, 1),

Point(132, 341, 1),

Point(119, 339, 1),

Point(120, 329, 1),

Point(126, 319, 1),

Point(133, 342, 1),

Point(120, 340, 1),

Point(120, 315, 1),

Point(126, 318, 1),

Point(132, 334, 1),

Point(120, 327, 1),

Point(124, 331, 1),

Point(134, 335, 1),

Point(137, 344, 1),

Point(124, 342, 1),

])

Down_2 = Template('Down_2' , [

Point(145, 209, 1),

Point(142, 232, 1),

Point(130, 269, 1),

Point(126, 228, 1),

Point(164, 207, 1),

Point(169, 229, 1),

Point(137, 255, 1),

Point(146, 210, 1),

Point(174, 206, 1),

Point(181, 227, 1),

Point(146, 252, 1),

Point(156, 205, 1),

Point(184, 214, 1),

Point(191, 234, 1),

Point(152, 257, 1),

Point(165, 212, 1),

Point(187, 212, 1),

Point(195, 232, 1),

Point(161, 257, 1),

Point(171, 210, 1),

Point(186, 216, 1),

Point(194, 235, 1),

Point(160, 260, 1),

Point(171, 215, 1),

Point(184, 216, 1),

Point(191, 236, 1),

Point(159, 261, 1),

Point(169, 215, 1),

Point(182, 219, 1),

Point(189, 239, 1),

Point(158, 264, 1),

Point(166, 221, 1),

Point(183, 222, 1),

Point(190, 241, 1),

Point(158, 266, 1),

Point(168, 224, 1),

Point(186, 224, 1),

Point(194, 242, 1),

Point(161, 267, 1),

Point(171, 226, 1),

Point(186, 224, 1),

Point(194, 243, 1),

Point(161, 268, 1),

Point(171, 225, 1),

Point(185, 225, 1),

Point(193, 243, 1),

Point(160, 268, 1),

Point(170, 227, 1),

Point(183, 225, 1),

Point(192, 245, 1),

Point(160, 271, 1),

Point(168, 231, 1),

Point(183, 226, 1),

Point(191, 247, 1),

Point(159, 273, 1),

Point(167, 235, 1),

Point(185, 230, 1),

Point(193, 251, 1),

Point(159, 276, 1),

Point(169, 237, 1),

Point(188, 235, 1),

Point(195, 257, 1),

Point(161, 280, 1),

Point(169, 239, 1),

Point(188, 242, 1),

Point(196, 262, 1),

Point(161, 284, 1),

Point(169, 244, 1),

Point(177, 245, 1),

Point(180, 265, 1),

Point(148, 290, 1),

Point(152, 263, 1),

Point(171, 247, 1),

Point(175, 267, 1),

Point(144, 292, 1),

Point(146, 269, 1),

Point(169, 246, 1),

Point(173, 267, 1),

Point(143, 292, 1),

Point(142, 266, 1),

Point(146, 245, 1),

Point(154, 265, 1),

Point(139, 291, 1),

Point(132, 263, 1),

Point(90, 250, 1),

Point(101, 268, 1),

Point(98, 296, 1),

Point(66, 265, 1),

Point(73, 254, 1),

Point(82, 270, 1),

Point(79, 297, 1),

Point(51, 266, 1),

Point(66, 254, 1),

Point(81, 269, 1),

Point(76, 296, 1),

Point(47, 265, 1),

Point(72, 253, 1),

Point(83, 269, 1),

Point(78, 297, 1),

Point(48, 264, 1),

Point(77, 253, 1),

Point(91, 269, 1),

Point(85, 297, 1),

Point(55, 264, 1),

Point(83, 252, 1),

Point(91, 269, 1),

Point(87, 299, 1),

Point(57, 265, 1),

Point(68, 254, 1),

Point(81, 270, 1),

Point(75, 299, 1),

Point(48, 265, 1),

Point(59, 255, 1),

Point(73, 270, 1),

Point(67, 299, 1),

Point(44, 265, 1),

Point(74, 263, 1),

Point(80, 276, 1),

Point(97, 304, 1),

Point(47, 272, 1),

Point(94, 265, 1),

Point(105, 278, 1),

Point(112, 305, 1),

Point(95, 276, 1),

Point(114, 267, 1),

Point(125, 279, 1),

Point(121, 307, 1),

Point(110, 279, 1),

Point(121, 265, 1),

Point(131, 278, 1),

Point(124, 306, 1),

Point(115, 278, 1),

Point(140, 265, 1),

Point(143, 278, 1),

Point(132, 307, 1),

Point(127, 279, 1),

Point(145, 266, 1),

Point(155, 279, 1),

Point(134, 308, 1),

Point(135, 280, 1),

Point(147, 265, 1),

Point(158, 278, 1),

Point(137, 308, 1),

Point(138, 280, 1),

Point(146, 267, 1),

Point(152, 280, 1),

Point(135, 308, 1),

Point(135, 282, 1),

Point(141, 273, 1),

Point(147, 284, 1),

Point(133, 310, 1),

Point(129, 286, 1),

Point(139, 274, 1),

Point(147, 285, 1),

Point(136, 310, 1),

Point(130, 287, 1),

Point(140, 302, 1),

Point(149, 311, 1),

Point(140, 328, 1),

Point(132, 314, 1),

Point(143, 294, 1),

Point(154, 304, 1),

Point(143, 324, 1),

Point(136, 305, 1),

Point(143, 293, 1),

Point(152, 299, 1),

Point(142, 320, 1),

Point(135, 302, 1),

Point(143, 290, 1),

Point(152, 298, 1),

Point(143, 319, 1),

Point(136, 300, 1),

Point(142, 289, 1),

Point(151, 296, 1),

Point(142, 319, 1),

Point(134, 299, 1),

Point(141, 307, 1),

Point(151, 313, 1),

Point(141, 333, 1),

Point(134, 319, 1),

Point(135, 299, 1),

Point(150, 319, 1),

Point(141, 337, 1),

Point(133, 324, 1),

Point(138, 295, 1),

Point(149, 317, 1),

Point(141, 336, 1),

Point(133, 321, 1),

Point(140, 294, 1),

Point(149, 314, 1),

Point(141, 333, 1),

Point(132, 317, 1),

Point(142, 289, 1),

Point(149, 299, 1),

Point(141, 322, 1),

Point(133, 300, 1),

Point(142, 280, 1),

Point(147, 288, 1),

Point(141, 314, 1),

Point(133, 291, 1),

Point(142, 276, 1),

Point(146, 284, 1),

Point(141, 311, 1),

Point(133, 289, 1),

Point(136, 274, 1),

Point(145, 286, 1),

Point(139, 310, 1),

Point(130, 289, 1),

Point(139, 274, 1),

Point(145, 285, 1),

Point(140, 311, 1),

Point(131, 290, 1),

Point(143, 274, 1),

Point(153, 286, 1),

Point(140, 311, 1),

Point(134, 291, 1),

])

Next = Template('Next' , [

Point(177, 176, 1),

Point(183, 190, 1),

Point(160, 215, 1),

Point(167, 180, 1),

Point(181, 168, 1),

Point(187, 182, 1),

Point(165, 207, 1),

Point(172, 172, 1),

Point(181, 166, 1),

Point(188, 182, 1),

Point(167, 206, 1),

Point(172, 171, 1),

Point(180, 167, 1),

Point(188, 181, 1),

Point(168, 206, 1),

Point(171, 171, 1),

Point(181, 168, 1),

Point(189, 183, 1),

Point(169, 207, 1),

Point(171, 171, 1),

Point(180, 166, 1),

Point(189, 181, 1),

Point(169, 205, 1),

Point(171, 170, 1),

Point(181, 167, 1),

Point(189, 181, 1),

Point(169, 206, 1),

Point(171, 170, 1),

Point(180, 166, 1),

Point(188, 181, 1),

Point(168, 206, 1),

Point(170, 169, 1),

Point(179, 167, 1),

Point(188, 181, 1),

Point(168, 206, 1),

Point(170, 170, 1),

Point(179, 167, 1),

Point(187, 182, 1),

Point(167, 207, 1),

Point(169, 170, 1),

Point(178, 166, 1),

Point(186, 181, 1),

Point(167, 205, 1),

Point(169, 168, 1),

Point(177, 165, 1),

Point(186, 180, 1),

Point(166, 205, 1),

Point(168, 168, 1),

Point(175, 165, 1),

Point(183, 180, 1),

Point(162, 205, 1),

Point(164, 168, 1),

Point(173, 165, 1),

Point(181, 179, 1),

Point(160, 205, 1),

Point(161, 168, 1),

Point(171, 165, 1),

Point(179, 179, 1),

Point(157, 205, 1),

Point(159, 168, 1),

Point(169, 165, 1),

Point(176, 179, 1),

Point(154, 205, 1),

Point(156, 169, 1),

Point(167, 165, 1),

Point(173, 179, 1),

Point(151, 205, 1),

Point(154, 169, 1),

Point(165, 165, 1),

Point(172, 179, 1),

Point(150, 205, 1),

Point(152, 169, 1),

Point(163, 165, 1),

Point(170, 180, 1),

Point(148, 205, 1),

Point(150, 169, 1),

Point(159, 165, 1),

Point(167, 179, 1),

Point(146, 205, 1),

Point(146, 169, 1),

Point(156, 165, 1),

Point(164, 179, 1),

Point(143, 205, 1),

Point(143, 169, 1),

Point(154, 165, 1),

Point(162, 179, 1),

Point(140, 205, 1),

Point(141, 169, 1),

Point(152, 164, 1),

Point(160, 179, 1),

Point(139, 205, 1),

Point(139, 169, 1),

Point(150, 162, 1),

Point(158, 177, 1),

Point(137, 204, 1),

Point(137, 168, 1),

Point(148, 161, 1),

Point(156, 177, 1),

Point(137, 203, 1),

Point(136, 167, 1),

Point(146, 161, 1),

Point(154, 176, 1),

Point(135, 203, 1),

Point(134, 167, 1),

Point(145, 160, 1),

Point(153, 175, 1),

Point(134, 203, 1),

Point(133, 167, 1),

Point(144, 159, 1),

Point(152, 174, 1),

Point(132, 202, 1),

Point(131, 166, 1),

Point(142, 158, 1),

Point(150, 173, 1),

Point(129, 202, 1),

Point(129, 166, 1),

Point(140, 158, 1),

Point(148, 173, 1),

Point(128, 202, 1),

Point(126, 166, 1),

Point(137, 158, 1),

Point(145, 173, 1),

Point(126, 202, 1),

Point(123, 166, 1),

Point(134, 158, 1),

Point(143, 173, 1),

Point(125, 202, 1),

Point(121, 166, 1),

Point(130, 158, 1),

Point(139, 173, 1),

Point(121, 204, 1),

Point(116, 166, 1),

Point(128, 158, 1),

Point(136, 173, 1),

Point(118, 204, 1),

Point(114, 166, 1),

Point(125, 159, 1),

Point(133, 173, 1),

Point(116, 204, 1),

Point(112, 166, 1),

Point(121, 160, 1),

Point(128, 174, 1),

Point(112, 206, 1),

Point(107, 168, 1),

Point(115, 161, 1),

Point(120, 174, 1),

Point(106, 208, 1),

Point(101, 170, 1),

Point(110, 161, 1),

Point(115, 174, 1),

Point(101, 209, 1),

Point(97, 170, 1),

Point(107, 161, 1),

Point(112, 174, 1),

Point(97, 209, 1),

Point(93, 171, 1),

Point(102, 161, 1),

Point(108, 174, 1),

Point(94, 209, 1),

Point(89, 171, 1),

Point(97, 162, 1),

Point(103, 175, 1),

Point(90, 210, 1),

Point(84, 171, 1),

Point(95, 163, 1),

Point(100, 175, 1),

Point(88, 211, 1),

Point(81, 172, 1),

Point(93, 165, 1),

Point(99, 177, 1),

Point(86, 212, 1),

Point(79, 174, 1),

Point(90, 166, 1),

Point(97, 179, 1),

Point(85, 212, 1),

Point(77, 175, 1),

Point(89, 168, 1),

Point(95, 180, 1),

Point(83, 213, 1),

Point(75, 177, 1),

Point(86, 168, 1),

Point(93, 180, 1),

Point(82, 213, 1),

Point(73, 177, 1),

Point(86, 168, 1),

Point(92, 180, 1),

Point(81, 213, 1),

Point(72, 177, 1),

Point(84, 168, 1),

Point(91, 179, 1),

Point(79, 213, 1),

Point(70, 176, 1),

Point(83, 168, 1),

Point(90, 179, 1),

Point(78, 213, 1),

Point(68, 176, 1),

Point(81, 168, 1),

Point(88, 179, 1),

Point(77, 213, 1),

Point(67, 177, 1),

Point(80, 168, 1),

Point(87, 180, 1),

Point(75, 214, 1),

Point(65, 177, 1),

Point(78, 168, 1),

Point(85, 180, 1),

Point(74, 214, 1),

Point(62, 177, 1),

Point(75, 168, 1),

Point(83, 180, 1),

Point(73, 215, 1),

Point(61, 177, 1),

Point(73, 168, 1),

Point(81, 180, 1),

Point(72, 215, 1),

Point(59, 177, 1),

Point(72, 168, 1),

Point(81, 180, 1),

Point(71, 215, 1),

Point(58, 177, 1),

Point(70, 168, 1),

Point(79, 180, 1),

Point(70, 216, 1),

Point(56, 177, 1),

Point(70, 169, 1),

Point(78, 180, 1),

Point(69, 217, 1),

Point(56, 178, 1),

Point(69, 170, 1),

Point(77, 181, 1),

Point(68, 218, 1),

Point(55, 179, 1),

Point(69, 171, 1),

Point(77, 181, 1),

Point(68, 219, 1),

Point(55, 179, 1),

Point(69, 171, 1),

Point(77, 181, 1),

Point(68, 219, 1),

Point(55, 179, 1),

])

Next_1 = Template('Next_1' , [

Point(169, 187, 1),

Point(178, 207, 1),

Point(148, 241, 1),

Point(151, 197, 1),

Point(179, 187, 1),

Point(189, 207, 1),

Point(162, 239, 1),

Point(174, 195, 1),

Point(166, 185, 1),

Point(165, 204, 1),

Point(148, 241, 1),

Point(154, 197, 1),

Point(168, 184, 1),

Point(169, 204, 1),

Point(151, 238, 1),

Point(158, 196, 1),

Point(164, 180, 1),

Point(172, 196, 1),

Point(151, 236, 1),

Point(152, 186, 1),

Point(176, 180, 1),

Point(186, 199, 1),

Point(158, 235, 1),

Point(161, 186, 1),

Point(175, 179, 1),

Point(186, 198, 1),

Point(158, 235, 1),

Point(161, 183, 1),

Point(174, 179, 1),

Point(185, 199, 1),

Point(156, 234, 1),

Point(160, 182, 1),

Point(174, 178, 1),

Point(185, 198, 1),

Point(157, 233, 1),

Point(159, 181, 1),

Point(171, 179, 1),

Point(157, 206, 1),

Point(149, 241, 1),

Point(141, 203, 1),

Point(167, 176, 1),

Point(161, 197, 1),

Point(150, 240, 1),

Point(148, 188, 1),

Point(169, 175, 1),

Point(166, 195, 1),

Point(152, 239, 1),

Point(156, 188, 1),

Point(171, 175, 1),

Point(172, 192, 1),

Point(155, 238, 1),

Point(163, 188, 1),

Point(175, 174, 1),

Point(182, 187, 1),

Point(158, 236, 1),

Point(163, 181, 1),

Point(176, 174, 1),

Point(185, 189, 1),

Point(158, 236, 1),

Point(163, 179, 1),

Point(175, 174, 1),

Point(182, 189, 1),

Point(158, 236, 1),

Point(165, 180, 1),

Point(175, 173, 1),

Point(181, 189, 1),

Point(157, 234, 1),

Point(167, 180, 1),

Point(172, 173, 1),

Point(179, 189, 1),

Point(157, 234, 1),

Point(165, 182, 1),

Point(168, 174, 1),

Point(170, 196, 1),

Point(153, 234, 1),

Point(161, 193, 1),

Point(160, 175, 1),

Point(167, 198, 1),

Point(150, 234, 1),

Point(158, 195, 1),

Point(161, 174, 1),

Point(167, 196, 1),

Point(150, 234, 1),

Point(159, 194, 1),

Point(161, 174, 1),

Point(167, 196, 1),

Point(148, 234, 1),

Point(159, 193, 1),

Point(160, 175, 1),

Point(166, 197, 1),

Point(147, 236, 1),

Point(158, 194, 1),

Point(160, 175, 1),

Point(167, 197, 1),

Point(147, 237, 1),

Point(158, 194, 1),

Point(161, 176, 1),

Point(167, 197, 1),

Point(145, 238, 1),

Point(158, 194, 1),

Point(161, 178, 1),

Point(166, 197, 1),

Point(144, 239, 1),

Point(151, 193, 1),

Point(159, 178, 1),

Point(164, 197, 1),

Point(142, 239, 1),

Point(151, 193, 1),

Point(160, 178, 1),

Point(166, 197, 1),

Point(144, 239, 1),

Point(155, 194, 1),

Point(165, 178, 1),

Point(171, 195, 1),

Point(146, 237, 1),

Point(155, 188, 1),

Point(168, 174, 1),

Point(176, 193, 1),

Point(147, 232, 1),

Point(155, 179, 1),

Point(168, 174, 1),

Point(178, 193, 1),

Point(148, 229, 1),

Point(154, 177, 1),

Point(168, 170, 1),

Point(179, 190, 1),

Point(148, 225, 1),

Point(154, 173, 1),

Point(168, 170, 1),

Point(178, 190, 1),

Point(148, 225, 1),

Point(154, 173, 1),

Point(168, 170, 1),

Point(178, 190, 1),

Point(148, 225, 1),

Point(153, 174, 1),

Point(168, 170, 1),

Point(179, 190, 1),

Point(147, 225, 1),

Point(152, 173, 1),

Point(168, 169, 1),

Point(178, 190, 1),

Point(145, 225, 1),

Point(149, 172, 1),

Point(168, 169, 1),

Point(180, 190, 1),

Point(145, 225, 1),

Point(149, 172, 1),

Point(167, 166, 1),

Point(180, 189, 1),

Point(144, 225, 1),

Point(148, 169, 1),

Point(166, 166, 1),

Point(180, 189, 1),

Point(144, 225, 1),

Point(146, 168, 1),

Point(165, 166, 1),

Point(179, 189, 1),

Point(142, 225, 1),

Point(145, 168, 1),

Point(163, 166, 1),

Point(177, 189, 1),

Point(140, 225, 1),

Point(143, 169, 1),

Point(159, 166, 1),

Point(173, 190, 1),

Point(136, 226, 1),

Point(138, 169, 1),

Point(158, 166, 1),

Point(171, 190, 1),

Point(135, 226, 1),

Point(136, 169, 1),

Point(156, 166, 1),

Point(170, 190, 1),

Point(133, 225, 1),

Point(135, 169, 1),

Point(151, 165, 1),

Point(164, 189, 1),

Point(129, 224, 1),

Point(132, 168, 1),

Point(145, 164, 1),

Point(157, 187, 1),

Point(123, 222, 1),

Point(127, 167, 1),

Point(137, 162, 1),

Point(148, 184, 1),

Point(114, 220, 1),

Point(121, 166, 1),

Point(131, 160, 1),

Point(139, 181, 1),

Point(106, 217, 1),

Point(112, 163, 1),

Point(124, 158, 1),

Point(132, 179, 1),

Point(99, 215, 1),

Point(105, 162, 1),

Point(120, 154, 1),

Point(127, 174, 1),

Point(98, 212, 1),

Point(103, 160, 1),

Point(116, 151, 1),

Point(123, 172, 1),

Point(93, 211, 1),

Point(98, 158, 1),

Point(114, 152, 1),

Point(122, 173, 1),

Point(92, 211, 1),

Point(95, 158, 1),

Point(107, 151, 1),

Point(116, 172, 1),

Point(86, 211, 1),

Point(88, 158, 1),

Point(102, 151, 1),

Point(110, 171, 1),

Point(82, 211, 1),

Point(84, 158, 1),

Point(95, 151, 1),

Point(102, 171, 1),

Point(77, 212, 1),

Point(76, 158, 1),

Point(90, 151, 1),

Point(99, 171, 1),

Point(74, 212, 1),

Point(71, 158, 1),

Point(85, 151, 1),

Point(94, 171, 1),

Point(71, 212, 1),

Point(67, 158, 1),

Point(82, 151, 1),

Point(89, 171, 1),

Point(67, 213, 1),

Point(64, 158, 1),

Point(80, 151, 1),

Point(87, 171, 1),

Point(66, 213, 1),

Point(63, 158, 1),

Point(77, 151, 1),

Point(83, 171, 1),

Point(62, 214, 1),

Point(61, 158, 1),

Point(74, 151, 1),

Point(81, 174, 1),

Point(59, 219, 1),

Point(58, 159, 1),

Point(71, 151, 1),

Point(78, 174, 1),

Point(57, 220, 1),

Point(54, 159, 1),

Point(66, 151, 1),

Point(73, 174, 1),

Point(54, 223, 1),

Point(49, 159, 1),

Point(64, 151, 1),

Point(71, 175, 1),

Point(52, 223, 1),

Point(47, 160, 1),

Point(60, 155, 1),

Point(68, 181, 1),

Point(50, 229, 1),

Point(44, 168, 1),

Point(59, 157, 1),

Point(66, 183, 1),

Point(49, 231, 1),

Point(42, 170, 1),

Point(56, 158, 1),

Point(64, 184, 1),

Point(47, 234, 1),

Point(38, 174, 1),

Point(51, 158, 1),

Point(58, 183, 1),

Point(44, 234, 1),

Point(35, 175, 1),

Point(48, 158, 1),

Point(55, 183, 1),

Point(42, 234, 1),

Point(33, 174, 1),

Point(45, 158, 1),

Point(52, 183, 1),

Point(39, 233, 1),

Point(29, 176, 1),

Point(42, 158, 1),

Point(50, 184, 1),

Point(38, 232, 1),

Point(29, 175, 1),

Point(42, 166, 1),

Point(47, 194, 1),

Point(37, 232, 1),

Point(26, 177, 1),

Point(40, 166, 1),

Point(48, 194, 1),

Point(35, 232, 1),

Point(25, 179, 1),

Point(40, 167, 1),

Point(48, 195, 1),

Point(34, 233, 1),

Point(22, 188, 1),

Point(37, 168, 1),

Point(47, 195, 1),

Point(32, 232, 1),

Point(22, 186, 1),

Point(39, 271, 1),

Point(49, 280, 1),

Point(41, 299, 1),

Point(24, 282, 1),

Point(38, 226, 1),

Point(48, 246, 1),

Point(41, 274, 1),

Point(24, 243, 1),

Point(36, 213, 1),

Point(47, 241, 1),

Point(41, 267, 1),

Point(23, 239, 1),

Point(46, 305, 1),

Point(59, 311, 1),

Point(52, 324, 1),

Point(34, 317, 1),

Point(46, 273, 1),

Point(59, 283, 1),

Point(52, 302, 1),

Point(35, 284, 1),

Point(48, 295, 1),

Point(61, 302, 1),

Point(54, 317, 1),

Point(37, 306, 1),

Point(53, 327, 1),

Point(66, 330, 1),

Point(58, 340, 1),

Point(42, 338, 1),

Point(48, 290, 1),

Point(62, 303, 1),

Point(58, 324, 1),

Point(39, 306, 1),

Point(43, 278, 1),

Point(58, 296, 1),

Point(54, 323, 1),

Point(34, 299, 1),

Point(40, 272, 1),

Point(55, 288, 1),

Point(51, 315, 1),

Point(31, 289, 1),

Point(40, 275, 1),

Point(54, 287, 1),

Point(50, 309, 1),

Point(30, 288, 1),

Point(43, 304, 1),

Point(57, 310, 1),

Point(51, 325, 1),

Point(33, 315, 1),

Point(40, 270, 1),

Point(54, 279, 1),

Point(49, 299, 1),

Point(30, 281, 1),

Point(40, 268, 1),

Point(54, 276, 1),

Point(49, 296, 1),

Point(30, 278, 1),

])

Next_2 = Template('Next_2' , [

Point(190, 173, 1),

Point(187, 189, 1),

Point(170, 229, 1),

Point(189, 183, 1),

Point(203, 162, 1),

Point(198, 178, 1),

Point(181, 216, 1),

Point(202, 173, 1),

Point(205, 168, 1),

Point(201, 184, 1),

Point(186, 222, 1),

Point(206, 177, 1),

Point(204, 169, 1),

Point(202, 187, 1),

Point(186, 226, 1),

Point(204, 178, 1),

Point(207, 164, 1),

Point(205, 182, 1),

Point(188, 223, 1),

Point(207, 174, 1),

Point(212, 163, 1),

Point(210, 181, 1),

Point(192, 222, 1),

Point(211, 172, 1),

Point(212, 163, 1),

Point(209, 181, 1),

Point(192, 221, 1),

Point(210, 172, 1),

Point(209, 164, 1),

Point(207, 183, 1),

Point(189, 222, 1),

Point(207, 172, 1),

Point(209, 165, 1),

Point(207, 184, 1),

Point(189, 223, 1),

Point(208, 172, 1),

Point(209, 165, 1),

Point(207, 184, 1),

Point(190, 224, 1),

Point(208, 172, 1),

Point(208, 165, 1),

Point(206, 183, 1),

Point(188, 224, 1),

Point(207, 172, 1),

Point(207, 165, 1),

Point(205, 183, 1),

Point(188, 224, 1),

Point(206, 172, 1),

Point(206, 166, 1),

Point(204, 184, 1),

Point(187, 223, 1),

Point(204, 173, 1),

Point(205, 166, 1),

Point(204, 184, 1),

Point(185, 224, 1),

Point(202, 173, 1),

Point(204, 166, 1),

Point(202, 184, 1),

Point(184, 223, 1),

Point(201, 173, 1),

Point(203, 165, 1),

Point(202, 182, 1),

Point(184, 222, 1),

Point(200, 171, 1),

Point(203, 165, 1),

Point(202, 182, 1),

Point(184, 220, 1),

Point(199, 170, 1),

Point(201, 164, 1),

Point(202, 182, 1),

Point(183, 220, 1),

Point(197, 170, 1),

Point(200, 164, 1),

Point(201, 182, 1),

Point(183, 220, 1),

Point(195, 170, 1),

Point(199, 164, 1),

Point(201, 182, 1),

Point(183, 221, 1),

Point(194, 171, 1),

Point(199, 164, 1),

Point(200, 182, 1),

Point(183, 220, 1),

Point(193, 170, 1),

Point(199, 164, 1),

Point(200, 182, 1),

Point(182, 220, 1),

Point(193, 170, 1),

Point(198, 164, 1),

Point(200, 182, 1),

Point(182, 219, 1),

Point(192, 170, 1),

Point(198, 164, 1),

Point(200, 182, 1),

Point(181, 219, 1),

Point(191, 170, 1),

Point(196, 164, 1),

Point(199, 182, 1),

Point(180, 220, 1),

Point(190, 170, 1),

Point(196, 164, 1),

Point(199, 182, 1),

Point(179, 219, 1),

Point(189, 170, 1),

Point(196, 163, 1),

Point(199, 181, 1),

Point(179, 218, 1),

Point(189, 169, 1),

Point(196, 163, 1),

Point(199, 181, 1),

Point(179, 218, 1),

Point(189, 169, 1),

Point(195, 164, 1),

Point(198, 183, 1),

Point(178, 219, 1),

Point(188, 170, 1),

Point(194, 166, 1),

Point(198, 185, 1),

Point(176, 222, 1),

Point(187, 171, 1),

Point(194, 166, 1),

Point(198, 186, 1),

Point(175, 222, 1),

Point(186, 171, 1),

Point(193, 166, 1),

Point(197, 186, 1),

Point(174, 222, 1),

Point(185, 170, 1),

Point(193, 167, 1),

Point(197, 188, 1),

Point(174, 222, 1),

Point(185, 171, 1),

Point(192, 168, 1),

Point(196, 189, 1),

Point(173, 222, 1),

Point(184, 171, 1),

Point(190, 169, 1),

Point(195, 191, 1),

Point(171, 222, 1),

Point(181, 171, 1),

Point(190, 170, 1),

Point(195, 192, 1),

Point(171, 223, 1),

Point(180, 172, 1),

Point(189, 170, 1),

Point(195, 192, 1),

Point(170, 223, 1),

Point(179, 172, 1),

Point(188, 170, 1),

Point(194, 192, 1),

Point(170, 223, 1),

Point(179, 172, 1),

Point(187, 170, 1),

Point(193, 192, 1),

Point(169, 223, 1),

Point(177, 172, 1),

Point(186, 169, 1),

Point(192, 191, 1),

Point(168, 223, 1),

Point(176, 171, 1),

Point(185, 169, 1),

Point(191, 191, 1),

Point(168, 223, 1),

Point(176, 171, 1),

Point(185, 169, 1),

Point(191, 191, 1),

Point(167, 224, 1),

Point(175, 171, 1),

Point(185, 167, 1),

Point(191, 190, 1),

Point(167, 223, 1),

Point(175, 171, 1),

Point(184, 167, 1),

Point(190, 190, 1),

Point(167, 223, 1),

Point(174, 171, 1),

Point(184, 168, 1),

Point(190, 192, 1),

Point(166, 224, 1),

Point(174, 171, 1),

Point(181, 170, 1),

Point(186, 194, 1),

Point(159, 228, 1),

Point(170, 174, 1),

Point(178, 169, 1),

Point(184, 194, 1),

Point(156, 229, 1),

Point(168, 174, 1),

Point(176, 168, 1),

Point(182, 193, 1),

Point(156, 229, 1),

Point(166, 173, 1),

Point(175, 170, 1),

Point(181, 196, 1),

Point(154, 232, 1),

Point(165, 176, 1),

Point(174, 172, 1),

Point(180, 198, 1),

Point(152, 235, 1),

Point(162, 177, 1),

Point(172, 172, 1),

Point(179, 198, 1),

Point(153, 234, 1),

Point(160, 177, 1),

Point(172, 172, 1),

Point(180, 198, 1),

Point(153, 233, 1),

Point(160, 176, 1),

Point(172, 173, 1),

Point(180, 200, 1),

Point(153, 234, 1),

Point(160, 176, 1),

Point(172, 175, 1),

Point(180, 201, 1),

Point(153, 234, 1),

Point(159, 176, 1),

Point(172, 176, 1),

Point(180, 202, 1),

Point(152, 234, 1),

Point(158, 176, 1),

Point(171, 177, 1),

Point(179, 203, 1),

Point(150, 235, 1),

Point(158, 177, 1),

Point(170, 177, 1),

Point(179, 203, 1),

Point(149, 235, 1),

Point(156, 177, 1),

Point(170, 174, 1),

Point(178, 200, 1),

Point(150, 233, 1),

Point(156, 175, 1),

Point(170, 174, 1),

Point(177, 200, 1),

Point(149, 233, 1),

Point(156, 175, 1),

Point(170, 174, 1),

Point(178, 200, 1),

Point(149, 232, 1),

Point(156, 174, 1),

Point(169, 171, 1),

Point(177, 196, 1),

Point(149, 227, 1),

Point(156, 173, 1),

Point(169, 171, 1),

Point(177, 196, 1),

Point(149, 227, 1),

Point(155, 173, 1),

Point(168, 171, 1),

Point(177, 196, 1),

Point(149, 227, 1),

Point(155, 172, 1),

Point(167, 169, 1),

Point(176, 193, 1),

Point(149, 224, 1),

Point(154, 171, 1),

Point(166, 169, 1),

Point(176, 193, 1),

Point(149, 224, 1),

Point(152, 171, 1),

Point(165, 174, 1),

Point(175, 198, 1),

Point(147, 229, 1),

Point(150, 175, 1),

Point(164, 176, 1),

Point(175, 199, 1),

Point(146, 230, 1),

Point(149, 176, 1),

Point(161, 176, 1),

Point(173, 200, 1),

Point(144, 230, 1),

Point(146, 177, 1),

Point(159, 174, 1),

Point(171, 198, 1),

Point(142, 230, 1),

Point(145, 176, 1),

Point(156, 174, 1),

Point(167, 197, 1),

Point(139, 230, 1),

Point(142, 176, 1),

Point(155, 174, 1),

Point(166, 197, 1),

Point(137, 230, 1),

Point(141, 176, 1),

Point(150, 173, 1),

Point(162, 196, 1),

Point(133, 231, 1),

Point(137, 176, 1),

Point(146, 169, 1),

Point(158, 192, 1),

Point(132, 229, 1),

Point(134, 173, 1),

Point(144, 167, 1),

Point(157, 190, 1),

Point(131, 228, 1),

Point(132, 172, 1),

Point(144, 167, 1),

Point(156, 190, 1),

Point(131, 227, 1),

Point(132, 172, 1),

Point(141, 165, 1),

Point(152, 188, 1),

Point(128, 226, 1),

Point(130, 171, 1),

Point(139, 163, 1),

Point(149, 184, 1),

Point(125, 224, 1),

Point(129, 169, 1),

Point(136, 162, 1),

Point(145, 183, 1),

Point(122, 224, 1),

Point(127, 169, 1),

Point(136, 162, 1),

Point(144, 182, 1),

Point(120, 224, 1),

Point(127, 169, 1),

Point(134, 162, 1),

Point(142, 182, 1),

Point(118, 224, 1),

Point(126, 169, 1),

Point(133, 160, 1),

Point(140, 181, 1),

Point(118, 222, 1),

Point(124, 168, 1),

Point(134, 161, 1),

Point(141, 181, 1),

Point(118, 222, 1),

Point(125, 168, 1),

Point(132, 161, 1),

Point(140, 181, 1),

Point(115, 222, 1),

Point(123, 167, 1),

Point(132, 161, 1),

Point(140, 181, 1),

Point(115, 221, 1),

Point(123, 167, 1),

Point(125, 163, 1),

Point(132, 183, 1),

Point(104, 229, 1),

Point(111, 174, 1),

Point(124, 163, 1),

Point(130, 183, 1),

Point(100, 230, 1),

Point(109, 174, 1),

Point(113, 167, 1),

Point(113, 199, 1),

Point(88, 239, 1),

Point(92, 193, 1),

Point(82, 199, 1),

Point(91, 217, 1),

Point(74, 250, 1),

Point(60, 214, 1),

Point(95, 196, 1),

Point(98, 213, 1),

Point(76, 247, 1),

Point(74, 207, 1),

Point(101, 187, 1),

Point(105, 200, 1),

Point(81, 245, 1),

Point(82, 197, 1),

Point(103, 184, 1),

Point(108, 198, 1),

Point(84, 244, 1),

Point(82, 197, 1),

Point(99, 184, 1),

Point(102, 195, 1),

Point(79, 242, 1),

Point(75, 196, 1),

Point(93, 177, 1),

Point(96, 192, 1),

Point(75, 239, 1),

Point(71, 195, 1),

Point(92, 172, 1),

Point(94, 190, 1),

Point(74, 237, 1),

Point(72, 188, 1),

Point(79, 174, 1),

Point(82, 194, 1),

Point(66, 238, 1),

Point(61, 192, 1),

Point(80, 167, 1),

Point(81, 192, 1),

Point(64, 237, 1),

Point(56, 191, 1),

Point(76, 168, 1),

Point(78, 193, 1),

Point(60, 238, 1),

Point(56, 190, 1),

Point(71, 176, 1),

Point(73, 198, 1),

Point(56, 242, 1),

Point(51, 194, 1),

Point(70, 177, 1),

Point(73, 198, 1),

Point(56, 241, 1),

Point(52, 194, 1),

Point(70, 176, 1),

Point(72, 197, 1),

Point(56, 241, 1),

Point(53, 191, 1),

Point(67, 177, 1),

Point(70, 197, 1),

Point(54, 241, 1),

Point(51, 192, 1),

Point(67, 177, 1),

Point(70, 197, 1),

Point(54, 241, 1),

Point(51, 191, 1),

Point(67, 178, 1),

Point(70, 198, 1),

Point(54, 241, 1),

Point(51, 191, 1),

Point(67, 179, 1),

Point(70, 198, 1),

Point(54, 241, 1),

Point(51, 191, 1),

Point(67, 175, 1),

Point(71, 195, 1),

Point(55, 238, 1),

Point(51, 185, 1),

Point(66, 176, 1),

Point(69, 195, 1),

Point(54, 238, 1),

Point(50, 186, 1),

Point(62, 178, 1),

Point(65, 197, 1),

Point(51, 240, 1),

Point(48, 190, 1),

Point(57, 186, 1),

Point(61, 207, 1),

Point(49, 243, 1),

Point(44, 197, 1),

Point(55, 185, 1),

Point(59, 206, 1),

Point(47, 246, 1),

Point(42, 197, 1),

Point(54, 185, 1),

Point(58, 205, 1),

Point(47, 246, 1),

Point(42, 197, 1),

Point(50, 250, 1),

Point(57, 251, 1),

Point(46, 276, 1),

Point(39, 252, 1),

Point(43, 224, 1),

Point(55, 234, 1),

Point(45, 267, 1),

Point(35, 233, 1),

Point(45, 218, 1),

Point(55, 228, 1),

Point(45, 265, 1),

Point(35, 226, 1),

Point(47, 213, 1),

Point(55, 231, 1),

Point(45, 263, 1),

Point(33, 229, 1),

Point(43, 180, 1),

Point(52, 206, 1),

Point(45, 247, 1),

Point(32, 189, 1),

Point(41, 184, 1),

Point(51, 215, 1),

Point(45, 256, 1),

Point(28, 205, 1),

Point(35, 208, 1),

Point(49, 227, 1),

Point(44, 263, 1),

Point(26, 219, 1),

Point(38, 232, 1),

Point(51, 249, 1),

Point(46, 283, 1),

Point(27, 247, 1),

Point(39, 238, 1),

Point(52, 255, 1),

Point(48, 290, 1),

Point(28, 255, 1),

Point(39, 247, 1),

Point(54, 263, 1),

Point(49, 295, 1),

Point(28, 263, 1),

Point(41, 250, 1),

Point(56, 265, 1),

Point(51, 296, 1),

Point(29, 263, 1),

])

pause = Template('pause' , [

Point(175, 152, 1),

Point(182, 166, 1),

Point(161, 192, 1),

Point(166, 154, 1),

Point(188, 140, 1),

Point(194, 154, 1),

Point(174, 178, 1),

Point(178, 140, 1),

Point(189, 139, 1),

Point(194, 153, 1),

Point(173, 177, 1),

Point(179, 140, 1),

Point(188, 138, 1),

Point(193, 152, 1),

Point(172, 177, 1),

Point(178, 139, 1),

Point(186, 137, 1),

Point(192, 150, 1),

Point(170, 176, 1),

Point(176, 139, 1),

Point(187, 136, 1),

Point(193, 150, 1),

Point(171, 175, 1),

Point(177, 139, 1),

Point(186, 137, 1),

Point(192, 150, 1),

Point(170, 175, 1),

Point(176, 139, 1),

Point(186, 136, 1),

Point(192, 149, 1),

Point(170, 175, 1),

Point(177, 139, 1),

Point(186, 137, 1),

Point(193, 150, 1),

Point(170, 176, 1),

Point(177, 140, 1),

Point(185, 136, 1),

Point(191, 149, 1),

Point(169, 176, 1),

Point(176, 140, 1),

Point(185, 136, 1),

Point(191, 149, 1),

Point(169, 176, 1),

Point(176, 140, 1),

Point(185, 136, 1),

Point(191, 148, 1),

Point(169, 176, 1),

Point(176, 140, 1),

Point(184, 135, 1),

Point(190, 148, 1),

Point(168, 175, 1),

Point(175, 139, 1),

Point(184, 135, 1),

Point(190, 147, 1),

Point(168, 174, 1),

Point(175, 139, 1),

Point(184, 135, 1),

Point(190, 147, 1),

Point(168, 174, 1),

Point(175, 139, 1),

Point(185, 135, 1),

Point(190, 147, 1),

Point(168, 174, 1),

Point(175, 139, 1),

Point(185, 135, 1),

Point(191, 147, 1),

Point(169, 174, 1),

Point(176, 139, 1),

Point(185, 135, 1),

Point(191, 148, 1),

Point(169, 175, 1),

Point(176, 139, 1),

Point(185, 135, 1),

Point(191, 148, 1),

Point(169, 175, 1),

Point(176, 139, 1),

Point(185, 135, 1),

Point(191, 147, 1),

Point(169, 174, 1),

Point(176, 138, 1),

Point(186, 135, 1),

Point(192, 147, 1),

Point(169, 174, 1),

Point(176, 138, 1),

Point(185, 135, 1),

Point(192, 147, 1),

Point(169, 174, 1),

Point(176, 138, 1),

Point(185, 135, 1),

Point(192, 147, 1),

Point(169, 174, 1),

Point(176, 138, 1),

Point(185, 134, 1),

Point(192, 147, 1),

Point(169, 174, 1),

Point(176, 137, 1),

Point(185, 133, 1),

Point(192, 146, 1),

Point(169, 173, 1),

Point(176, 136, 1),

Point(185, 133, 1),

Point(191, 145, 1),

Point(169, 173, 1),

Point(176, 136, 1),

Point(185, 132, 1),

Point(191, 145, 1),

Point(169, 173, 1),

Point(176, 136, 1),

Point(184, 132, 1),

Point(190, 145, 1),

Point(169, 172, 1),

Point(175, 135, 1),

Point(183, 132, 1),

Point(189, 145, 1),

Point(169, 172, 1),

Point(174, 135, 1),

Point(182, 132, 1),

Point(189, 145, 1),

Point(169, 172, 1),

Point(173, 135, 1),

Point(182, 132, 1),

Point(188, 145, 1),

Point(169, 172, 1),

Point(173, 135, 1),

Point(181, 132, 1),

Point(188, 145, 1),

Point(169, 172, 1),

Point(173, 135, 1),

Point(181, 132, 1),

Point(187, 145, 1),

Point(169, 172, 1),

Point(172, 135, 1),

Point(180, 132, 1),

Point(186, 145, 1),

Point(168, 172, 1),

Point(171, 136, 1),

Point(179, 132, 1),

Point(186, 145, 1),

Point(168, 172, 1),

Point(171, 136, 1),

Point(179, 132, 1),

Point(185, 145, 1),

Point(168, 172, 1),

Point(170, 136, 1),

Point(178, 132, 1),

Point(185, 145, 1),

Point(168, 172, 1),

Point(170, 136, 1),

Point(178, 132, 1),

Point(184, 145, 1),

Point(167, 172, 1),

Point(169, 136, 1),

Point(177, 132, 1),

Point(184, 145, 1),

Point(167, 172, 1),

Point(168, 135, 1),

Point(177, 132, 1),

Point(183, 145, 1),

Point(167, 172, 1),

Point(168, 135, 1),

Point(177, 132, 1),

Point(183, 146, 1),

Point(167, 171, 1),

Point(168, 135, 1),

Point(177, 132, 1),

Point(183, 146, 1),

Point(167, 171, 1),

Point(168, 135, 1),

Point(177, 132, 1),

Point(183, 146, 1),

Point(167, 171, 1),

Point(168, 135, 1),

Point(177, 132, 1),

Point(183, 146, 1),

Point(167, 171, 1),

Point(168, 135, 1),

Point(176, 132, 1),

Point(183, 146, 1),

Point(167, 171, 1),

Point(168, 135, 1),

Point(176, 133, 1),

Point(183, 147, 1),

Point(167, 172, 1),

Point(168, 136, 1),

Point(176, 133, 1),

Point(183, 147, 1),

Point(167, 172, 1),

Point(168, 136, 1),

Point(176, 133, 1),

Point(183, 147, 1),

Point(167, 172, 1),

Point(167, 136, 1),

Point(176, 134, 1),

Point(183, 148, 1),

Point(167, 172, 1),

Point(167, 137, 1),

Point(176, 134, 1),

Point(183, 149, 1),

Point(167, 173, 1),

Point(167, 138, 1),

Point(176, 135, 1),

Point(183, 149, 1),

Point(167, 173, 1),

Point(167, 138, 1),

Point(176, 137, 1),

Point(183, 152, 1),

Point(166, 175, 1),

Point(168, 140, 1),

Point(176, 138, 1),

Point(183, 152, 1),

Point(166, 175, 1),

Point(167, 141, 1),

Point(176, 138, 1),

Point(182, 152, 1),

Point(166, 175, 1),

Point(167, 141, 1),

Point(176, 139, 1),

Point(182, 153, 1),

Point(165, 175, 1),

Point(167, 141, 1),

Point(176, 140, 1),

Point(182, 153, 1),

Point(165, 176, 1),

Point(167, 142, 1),

Point(176, 141, 1),

Point(182, 154, 1),

Point(165, 177, 1),

Point(167, 144, 1),

Point(176, 142, 1),

Point(182, 155, 1),

Point(165, 178, 1),

Point(166, 145, 1),

Point(175, 142, 1),

Point(182, 155, 1),

Point(164, 179, 1),

Point(166, 145, 1),

Point(175, 142, 1),

Point(181, 156, 1),

Point(164, 179, 1),

Point(166, 146, 1),

Point(175, 143, 1),

Point(181, 157, 1),

Point(163, 180, 1),

Point(165, 147, 1),

Point(174, 144, 1),

Point(180, 158, 1),

Point(162, 181, 1),

Point(165, 148, 1),

Point(174, 145, 1),

Point(180, 158, 1),

Point(161, 182, 1),

Point(165, 149, 1),

Point(174, 145, 1),

Point(180, 159, 1),

Point(161, 182, 1),

Point(165, 150, 1),

Point(174, 145, 1),

Point(179, 159, 1),

Point(161, 182, 1),

Point(164, 150, 1),

Point(173, 145, 1),

Point(179, 159, 1),

Point(161, 182, 1),

Point(164, 149, 1),

Point(173, 145, 1),

Point(179, 158, 1),

Point(161, 182, 1),

Point(164, 149, 1),

Point(173, 145, 1),

Point(179, 158, 1),

Point(161, 181, 1),

Point(164, 149, 1),

Point(173, 145, 1),

Point(179, 158, 1),

Point(161, 181, 1),

Point(164, 149, 1),

Point(173, 144, 1),

Point(179, 157, 1),

Point(161, 180, 1),

Point(164, 148, 1),

Point(173, 144, 1),

Point(179, 157, 1),

Point(161, 180, 1),

Point(164, 148, 1),

Point(173, 144, 1),

Point(179, 157, 1),

Point(161, 180, 1),

Point(163, 148, 1),

Point(173, 144, 1),

Point(178, 157, 1),

Point(160, 180, 1),

Point(163, 148, 1),

Point(173, 144, 1),

Point(178, 157, 1),

Point(160, 180, 1),

Point(163, 148, 1),

Point(172, 144, 1),

Point(178, 157, 1),

Point(160, 180, 1),

Point(163, 147, 1),

Point(172, 144, 1),

Point(178, 156, 1),

Point(160, 180, 1),

Point(163, 147, 1),

Point(172, 143, 1),

Point(178, 156, 1),

Point(160, 180, 1),

Point(163, 147, 1),

Point(172, 143, 1),

Point(178, 156, 1),

Point(160, 179, 1),

Point(163, 147, 1),

Point(172, 143, 1),

Point(178, 156, 1),

Point(160, 180, 1),

Point(163, 147, 1),

Point(172, 143, 1),

Point(178, 156, 1),

Point(160, 179, 1),

Point(163, 147, 1),

Point(172, 143, 1),

Point(178, 156, 1),

Point(160, 179, 1),

Point(163, 147, 1),

Point(172, 143, 1),

Point(178, 156, 1),

Point(160, 179, 1),

Point(163, 147, 1),

Point(172, 143, 1),

Point(178, 156, 1),

Point(160, 179, 1),

Point(163, 147, 1),

])

pause_1 = Template('pause_1' , [

Point(179, 163, 1),

Point(184, 181, 1),

Point(162, 214, 1),

Point(171, 167, 1),

Point(192, 160, 1),

Point(193, 177, 1),

Point(169, 210, 1),

Point(183, 167, 1),

Point(192, 158, 1),

Point(193, 175, 1),

Point(170, 208, 1),

Point(184, 164, 1),

Point(194, 157, 1),

Point(195, 174, 1),

Point(170, 209, 1),

Point(186, 164, 1),

Point(193, 161, 1),

Point(195, 177, 1),

Point(170, 213, 1),

Point(184, 171, 1),

Point(192, 162, 1),

Point(194, 178, 1),

Point(169, 215, 1),

Point(183, 174, 1),

Point(193, 163, 1),

Point(195, 179, 1),

Point(170, 216, 1),

Point(183, 174, 1),

Point(194, 163, 1),

Point(197, 179, 1),

Point(170, 217, 1),

Point(184, 174, 1),

Point(194, 163, 1),

Point(198, 179, 1),

Point(172, 216, 1),

Point(185, 173, 1),

Point(195, 162, 1),

Point(199, 179, 1),

Point(173, 216, 1),

Point(187, 172, 1),

Point(195, 162, 1),

Point(198, 179, 1),

Point(174, 216, 1),

Point(187, 172, 1),

Point(195, 162, 1),

Point(199, 179, 1),

Point(174, 215, 1),

Point(189, 171, 1),

Point(196, 161, 1),

Point(199, 177, 1),

Point(176, 213, 1),

Point(191, 169, 1),

Point(196, 159, 1),

Point(199, 175, 1),

Point(177, 212, 1),

Point(191, 167, 1),

Point(196, 158, 1),

Point(199, 174, 1),

Point(178, 211, 1),

Point(192, 165, 1),

Point(196, 157, 1),

Point(199, 174, 1),

Point(178, 211, 1),

Point(191, 164, 1),

Point(195, 158, 1),

Point(198, 174, 1),

Point(178, 212, 1),

Point(191, 165, 1),

Point(194, 158, 1),

Point(197, 174, 1),

Point(177, 212, 1),

Point(191, 165, 1),

Point(193, 157, 1),

Point(196, 174, 1),

Point(176, 212, 1),

Point(190, 165, 1),

Point(192, 157, 1),

Point(194, 174, 1),

Point(176, 212, 1),

Point(189, 165, 1),

Point(190, 157, 1),

Point(193, 174, 1),

Point(174, 213, 1),

Point(186, 165, 1),

Point(190, 157, 1),

Point(192, 174, 1),

Point(173, 213, 1),

Point(185, 165, 1),

Point(190, 157, 1),

Point(191, 173, 1),

Point(172, 212, 1),

Point(184, 165, 1),

Point(189, 156, 1),

Point(191, 172, 1),

Point(172, 210, 1),

Point(184, 165, 1),

Point(189, 156, 1),

Point(191, 172, 1),

Point(172, 209, 1),

Point(184, 165, 1),

Point(189, 155, 1),

Point(190, 171, 1),

Point(172, 208, 1),

Point(183, 164, 1),

Point(187, 154, 1),

Point(189, 171, 1),

Point(170, 207, 1),

Point(181, 164, 1),

Point(186, 152, 1),

Point(187, 170, 1),

Point(168, 207, 1),

Point(179, 163, 1),

Point(185, 152, 1),

Point(186, 170, 1),

Point(167, 207, 1),

Point(177, 163, 1),

Point(183, 151, 1),

Point(185, 169, 1),

Point(165, 207, 1),

Point(175, 163, 1),

Point(181, 151, 1),

Point(182, 169, 1),

Point(163, 208, 1),

Point(173, 163, 1),

Point(181, 151, 1),

Point(182, 169, 1),

Point(161, 208, 1),

Point(172, 164, 1),

Point(181, 151, 1),

Point(182, 169, 1),

Point(161, 208, 1),

Point(171, 164, 1),

Point(181, 151, 1),

Point(182, 169, 1),

Point(161, 208, 1),

Point(172, 164, 1),

Point(181, 150, 1),

Point(182, 168, 1),

Point(161, 208, 1),

Point(172, 163, 1),

Point(181, 151, 1),

Point(182, 168, 1),

Point(161, 209, 1),

Point(172, 163, 1),

Point(181, 151, 1),

Point(181, 168, 1),

Point(161, 209, 1),

Point(172, 163, 1),

Point(181, 151, 1),

Point(181, 168, 1),

Point(161, 208, 1),

Point(172, 162, 1),

Point(181, 151, 1),

Point(181, 168, 1),

Point(161, 208, 1),

Point(172, 162, 1),

Point(180, 152, 1),

Point(181, 168, 1),

Point(160, 209, 1),

Point(172, 162, 1),

Point(180, 152, 1),

Point(181, 168, 1),

Point(160, 209, 1),

Point(172, 162, 1),

Point(181, 152, 1),

Point(181, 168, 1),

Point(160, 208, 1),

Point(172, 162, 1),

Point(181, 152, 1),

Point(181, 168, 1),

Point(160, 207, 1),

Point(172, 162, 1),

Point(181, 152, 1),

Point(181, 168, 1),

Point(160, 207, 1),

Point(172, 162, 1),

Point(181, 152, 1),

Point(181, 168, 1),

Point(160, 206, 1),

Point(172, 162, 1),

Point(181, 152, 1),

Point(181, 168, 1),

Point(160, 205, 1),

Point(172, 162, 1),

Point(181, 152, 1),

Point(181, 168, 1),

Point(161, 205, 1),

Point(172, 162, 1),

Point(181, 152, 1),

Point(181, 167, 1),

Point(161, 205, 1),

Point(172, 162, 1),

Point(181, 152, 1),

Point(181, 167, 1),

Point(161, 205, 1),

Point(172, 162, 1),

Point(181, 152, 1),

Point(181, 167, 1),

Point(161, 205, 1),

Point(172, 162, 1),

Point(181, 152, 1),

Point(181, 167, 1),

Point(161, 205, 1),

Point(173, 162, 1),

Point(181, 153, 1),

Point(181, 167, 1),

Point(161, 205, 1),

Point(173, 162, 1),

Point(181, 153, 1),

Point(182, 167, 1),

Point(161, 204, 1),

Point(173, 162, 1),

Point(181, 153, 1),

Point(182, 167, 1),

Point(162, 204, 1),

Point(173, 162, 1),

Point(181, 153, 1),

Point(182, 167, 1),

Point(162, 204, 1),

Point(173, 162, 1),

Point(181, 153, 1),

Point(182, 167, 1),

Point(162, 204, 1),

Point(173, 162, 1),

Point(181, 153, 1),

Point(182, 167, 1),

Point(162, 204, 1),

Point(173, 162, 1),

Point(181, 153, 1),

Point(182, 167, 1),

Point(162, 205, 1),

Point(173, 162, 1),

Point(181, 153, 1),

Point(182, 167, 1),

Point(161, 205, 1),

Point(173, 162, 1),

Point(181, 153, 1),

Point(182, 167, 1),

Point(161, 205, 1),

Point(173, 162, 1),

Point(181, 153, 1),

Point(182, 168, 1),

Point(162, 205, 1),

Point(173, 162, 1),

Point(181, 153, 1),

Point(182, 168, 1),

Point(162, 205, 1),

Point(173, 162, 1),

Point(181, 153, 1),

Point(182, 168, 1),

Point(162, 205, 1),

Point(173, 162, 1),

Point(181, 153, 1),

Point(182, 168, 1),

Point(162, 205, 1),

Point(173, 162, 1),

])

pause_2 = Template('pause_2' , [

Point(150, 232, 1),

Point(156, 251, 1),

Point(132, 280, 1),

Point(135, 238, 1),

Point(139, 241, 1),

Point(144, 261, 1),

Point(116, 292, 1),

Point(120, 250, 1),

Point(140, 240, 1),

Point(146, 260, 1),

Point(122, 290, 1),

Point(126, 248, 1),

Point(140, 241, 1),

Point(147, 260, 1),

Point(122, 290, 1),

Point(125, 248, 1),

Point(140, 239, 1),

Point(147, 258, 1),

Point(122, 288, 1),

Point(124, 247, 1),

Point(140, 239, 1),

Point(147, 259, 1),

Point(122, 288, 1),

Point(125, 246, 1),

Point(140, 240, 1),

Point(148, 260, 1),

Point(123, 290, 1),

Point(124, 248, 1),

Point(141, 240, 1),

Point(148, 260, 1),

Point(123, 290, 1),

Point(125, 248, 1),

Point(141, 240, 1),

Point(149, 260, 1),

Point(124, 290, 1),

Point(125, 248, 1),

Point(141, 239, 1),

Point(148, 259, 1),

Point(124, 289, 1),

Point(125, 248, 1),

Point(139, 239, 1),

Point(146, 257, 1),

Point(123, 289, 1),

Point(123, 248, 1),

Point(139, 239, 1),

Point(146, 257, 1),

Point(122, 288, 1),

Point(123, 248, 1),

Point(138, 238, 1),

Point(145, 256, 1),

Point(122, 288, 1),

Point(122, 247, 1),

Point(138, 238, 1),

Point(144, 256, 1),

Point(121, 288, 1),

Point(122, 247, 1),

Point(138, 238, 1),

Point(143, 256, 1),

Point(120, 288, 1),

Point(121, 247, 1),

Point(137, 238, 1),

Point(143, 256, 1),

Point(120, 288, 1),

Point(121, 247, 1),

Point(137, 238, 1),

Point(143, 256, 1),

Point(120, 288, 1),

Point(121, 247, 1),

Point(137, 238, 1),

Point(143, 256, 1),

Point(119, 288, 1),

Point(121, 247, 1),

Point(137, 238, 1),

Point(143, 256, 1),

Point(119, 288, 1),

Point(121, 247, 1),

Point(137, 238, 1),

Point(143, 256, 1),

Point(120, 288, 1),

Point(121, 247, 1),

Point(137, 237, 1),

Point(143, 256, 1),

Point(120, 288, 1),

Point(121, 247, 1),

Point(137, 238, 1),

Point(143, 256, 1),

Point(120, 288, 1),

Point(121, 247, 1),

Point(137, 238, 1),

Point(143, 256, 1),

Point(121, 288, 1),

Point(122, 247, 1),

Point(137, 237, 1),

Point(143, 256, 1),

Point(121, 288, 1),

Point(122, 247, 1),

Point(137, 237, 1),

Point(143, 256, 1),

Point(121, 289, 1),

Point(121, 247, 1),

Point(137, 237, 1),

Point(143, 256, 1),

Point(121, 289, 1),

Point(121, 247, 1),

Point(137, 236, 1),

Point(143, 255, 1),

Point(121, 289, 1),

Point(121, 247, 1),

Point(136, 237, 1),

Point(141, 257, 1),

Point(119, 289, 1),

Point(118, 249, 1),

Point(135, 237, 1),

Point(140, 258, 1),

Point(117, 291, 1),

Point(117, 250, 1),

Point(133, 239, 1),

Point(139, 258, 1),

Point(114, 293, 1),

Point(108, 255, 1),

Point(132, 239, 1),

Point(139, 259, 1),

Point(112, 294, 1),

Point(108, 257, 1),

Point(131, 240, 1),

Point(138, 259, 1),

Point(112, 295, 1),

Point(107, 258, 1),

Point(131, 240, 1),

Point(138, 259, 1),

Point(112, 295, 1),

Point(107, 258, 1),

Point(129, 243, 1),

Point(137, 261, 1),

Point(111, 297, 1),

Point(103, 262, 1),

Point(130, 244, 1),

Point(137, 261, 1),

Point(111, 298, 1),

Point(104, 262, 1),

Point(130, 244, 1),

Point(137, 261, 1),

Point(111, 297, 1),

Point(104, 261, 1),

Point(131, 244, 1),

Point(138, 261, 1),

Point(113, 297, 1),

Point(106, 261, 1),

Point(131, 244, 1),

Point(138, 261, 1),

Point(114, 297, 1),

Point(107, 261, 1),

Point(131, 244, 1),

Point(138, 261, 1),

Point(114, 297, 1),

Point(107, 261, 1),

Point(132, 244, 1),

Point(138, 261, 1),

Point(115, 296, 1),

Point(109, 258, 1),

Point(132, 244, 1),

Point(139, 261, 1),

Point(117, 296, 1),

Point(111, 258, 1),

Point(133, 244, 1),

Point(138, 261, 1),

Point(117, 294, 1),

Point(114, 256, 1),

Point(133, 244, 1),

Point(139, 262, 1),

Point(118, 294, 1),

Point(115, 255, 1),

Point(133, 244, 1),

Point(138, 262, 1),

Point(117, 294, 1),

Point(115, 255, 1),

Point(131, 246, 1),

Point(136, 262, 1),

Point(114, 295, 1),

Point(109, 258, 1),

Point(118, 251, 1),

Point(126, 270, 1),

Point(104, 299, 1),

Point(103, 268, 1),

Point(110, 264, 1),

Point(120, 277, 1),

Point(100, 303, 1),

Point(98, 275, 1),

Point(102, 269, 1),

Point(114, 281, 1),

Point(95, 305, 1),

Point(91, 279, 1),

Point(98, 270, 1),

Point(109, 282, 1),

Point(90, 306, 1),

Point(86, 280, 1),

Point(103, 267, 1),

Point(112, 281, 1),

Point(92, 306, 1),

Point(88, 278, 1),

Point(106, 265, 1),

Point(111, 280, 1),

Point(94, 306, 1),

Point(82, 277, 1),

Point(103, 264, 1),

Point(111, 279, 1),

Point(94, 305, 1),

Point(85, 277, 1),

Point(104, 263, 1),

Point(110, 279, 1),

Point(94, 305, 1),

Point(82, 276, 1),

Point(106, 262, 1),

Point(111, 278, 1),

Point(94, 304, 1),

Point(83, 273, 1),

Point(109, 262, 1),

Point(112, 278, 1),

Point(96, 304, 1),

Point(88, 273, 1),

Point(109, 262, 1),

Point(111, 278, 1),

Point(96, 304, 1),

Point(85, 273, 1),

Point(109, 262, 1),

Point(111, 278, 1),

Point(96, 304, 1),

Point(85, 273, 1),

Point(109, 261, 1),

Point(110, 278, 1),

Point(95, 303, 1),

Point(82, 272, 1),

Point(109, 261, 1),

Point(111, 278, 1),

Point(95, 304, 1),

Point(82, 272, 1),

Point(109, 261, 1),

Point(111, 278, 1),

Point(95, 304, 1),

Point(82, 272, 1),

Point(109, 262, 1),

Point(112, 279, 1),

Point(95, 304, 1),

Point(81, 273, 1),

Point(109, 262, 1),

Point(112, 279, 1),

Point(95, 304, 1),

Point(81, 273, 1),

Point(110, 262, 1),

Point(113, 279, 1),

Point(95, 304, 1),

Point(81, 273, 1),

Point(109, 263, 1),

Point(113, 281, 1),

Point(95, 305, 1),

Point(87, 278, 1),

Point(109, 263, 1),

Point(113, 283, 1),

Point(95, 306, 1),

Point(91, 282, 1),

Point(102, 263, 1),

Point(113, 284, 1),

Point(93, 306, 1),

Point(90, 282, 1),

Point(92, 270, 1),

Point(96, 284, 1),

Point(87, 307, 1),

Point(83, 283, 1),

Point(92, 270, 1),

Point(98, 283, 1),

Point(86, 307, 1),

Point(82, 282, 1),

Point(93, 271, 1),

Point(100, 283, 1),

Point(86, 307, 1),

Point(82, 282, 1),

Point(85, 272, 1),

Point(92, 283, 1),

Point(82, 308, 1),

Point(76, 283, 1),

Point(87, 278, 1),

Point(97, 288, 1),

Point(84, 308, 1),

Point(79, 287, 1),

Point(89, 307, 1),

Point(97, 315, 1),

Point(85, 311, 1),

Point(80, 315, 1),

Point(98, 298, 1),

Point(108, 308, 1),

Point(88, 311, 1),

Point(90, 308, 1),

])

Prev = Template('Prev' , [

Point(183, 188, 1),

Point(190, 203, 1),

Point(171, 230, 1),

Point(174, 191, 1),

Point(192, 179, 1),

Point(197, 194, 1),

Point(180, 221, 1),

Point(183, 184, 1),

Point(192, 178, 1),

Point(198, 192, 1),

Point(181, 220, 1),

Point(183, 182, 1),

Point(193, 175, 1),

Point(199, 189, 1),

Point(184, 217, 1),

Point(185, 179, 1),

Point(194, 175, 1),

Point(200, 189, 1),

Point(185, 217, 1),

Point(186, 178, 1),

Point(197, 176, 1),

Point(202, 189, 1),

Point(187, 217, 1),

Point(190, 178, 1),

Point(200, 176, 1),

Point(204, 188, 1),

Point(189, 217, 1),

Point(193, 178, 1),

Point(201, 177, 1),

Point(205, 189, 1),

Point(191, 220, 1),

Point(195, 180, 1),

Point(204, 176, 1),

Point(208, 188, 1),

Point(194, 220, 1),

Point(199, 179, 1),

Point(205, 179, 1),

Point(209, 191, 1),

Point(195, 223, 1),

Point(201, 182, 1),

Point(208, 180, 1),

Point(211, 192, 1),

Point(197, 224, 1),

Point(204, 184, 1),

Point(213, 182, 1),

Point(215, 194, 1),

Point(201, 225, 1),

Point(210, 186, 1),

Point(217, 183, 1),

Point(218, 195, 1),

Point(205, 226, 1),

Point(215, 186, 1),

Point(221, 183, 1),

Point(222, 195, 1),

Point(210, 224, 1),

Point(220, 187, 1),

Point(224, 183, 1),

Point(224, 195, 1),

Point(213, 224, 1),

Point(223, 188, 1),

Point(228, 183, 1),

Point(228, 195, 1),

Point(217, 223, 1),

Point(226, 188, 1),

Point(235, 183, 1),

Point(234, 194, 1),

Point(224, 221, 1),

Point(233, 188, 1),

Point(240, 183, 1),

Point(238, 194, 1),

Point(228, 221, 1),

Point(239, 188, 1),

Point(245, 184, 1),

Point(243, 194, 1),

Point(233, 221, 1),

Point(244, 188, 1),

Point(250, 183, 1),

Point(248, 194, 1),

Point(239, 220, 1),

Point(249, 187, 1),

Point(252, 184, 1),

Point(250, 195, 1),

Point(241, 220, 1),

Point(251, 188, 1),

Point(256, 185, 1),

Point(253, 196, 1),

Point(246, 220, 1),

Point(256, 189, 1),

Point(261, 186, 1),

Point(257, 197, 1),

Point(249, 221, 1),

Point(261, 191, 1),

Point(269, 184, 1),

Point(265, 194, 1),

Point(255, 220, 1),

Point(269, 189, 1),

Point(273, 184, 1),

Point(268, 194, 1),

Point(257, 220, 1),

Point(273, 189, 1),

Point(277, 181, 1),

Point(272, 192, 1),

Point(261, 220, 1),

Point(278, 187, 1),

Point(278, 181, 1),

Point(274, 192, 1),

Point(263, 220, 1),

Point(280, 187, 1),

Point(280, 180, 1),

Point(276, 190, 1),

Point(266, 220, 1),

Point(282, 186, 1),

Point(283, 176, 1),

Point(279, 187, 1),

Point(270, 218, 1),

Point(286, 183, 1),

Point(285, 174, 1),

Point(280, 185, 1),

Point(272, 217, 1),

Point(288, 182, 1),

Point(287, 172, 1),

Point(282, 183, 1),

Point(275, 215, 1),

Point(290, 180, 1),

Point(289, 172, 1),

Point(283, 183, 1),

Point(277, 214, 1),

Point(292, 180, 1),

Point(292, 171, 1),

Point(286, 183, 1),

Point(280, 213, 1),

Point(296, 179, 1),

Point(296, 168, 1),

Point(290, 180, 1),

Point(284, 211, 1),

Point(301, 177, 1),

Point(299, 167, 1),

Point(292, 179, 1),

Point(285, 210, 1),

Point(303, 176, 1),

Point(300, 166, 1),

Point(294, 178, 1),

Point(287, 209, 1),

Point(305, 175, 1),

Point(300, 165, 1),

Point(294, 177, 1),

Point(288, 208, 1),

Point(306, 173, 1),

Point(301, 165, 1),

Point(294, 177, 1),

Point(288, 208, 1),

Point(306, 173, 1),

Point(301, 164, 1),

Point(295, 176, 1),

Point(289, 207, 1),

Point(306, 172, 1),

Point(302, 164, 1),

Point(296, 176, 1),

Point(290, 206, 1),

Point(307, 171, 1),

Point(302, 164, 1),

Point(296, 176, 1),

Point(291, 206, 1),

Point(307, 171, 1),

Point(304, 163, 1),

Point(297, 176, 1),

Point(291, 206, 1),

Point(308, 171, 1),

Point(305, 163, 1),

Point(298, 176, 1),

Point(292, 206, 1),

Point(309, 171, 1),

Point(305, 164, 1),

Point(298, 176, 1),

Point(293, 207, 1),

Point(309, 172, 1),

Point(305, 164, 1),

Point(299, 176, 1),

Point(294, 207, 1),

Point(310, 172, 1),

Point(306, 164, 1),

Point(299, 176, 1),

Point(295, 207, 1),

Point(311, 172, 1),

Point(306, 166, 1),

Point(300, 178, 1),

Point(296, 209, 1),

Point(311, 174, 1),

Point(308, 167, 1),

Point(302, 179, 1),

Point(297, 209, 1),

Point(312, 175, 1),

Point(309, 169, 1),

Point(303, 180, 1),

Point(299, 210, 1),

Point(314, 177, 1),

Point(311, 171, 1),

Point(304, 181, 1),

Point(300, 212, 1),

Point(315, 178, 1),

Point(312, 172, 1),

Point(306, 182, 1),

Point(301, 212, 1),

Point(316, 180, 1),

Point(314, 173, 1),

Point(308, 183, 1),

Point(303, 213, 1),

Point(318, 180, 1),

Point(317, 173, 1),

Point(310, 183, 1),

Point(305, 213, 1),

Point(321, 180, 1),

Point(318, 173, 1),

Point(311, 183, 1),

Point(306, 213, 1),

Point(322, 180, 1),

Point(319, 174, 1),

Point(312, 183, 1),

Point(307, 213, 1),

Point(323, 180, 1),

Point(320, 174, 1),

Point(314, 184, 1),

Point(308, 213, 1),

Point(325, 181, 1),

Point(321, 175, 1),

Point(315, 184, 1),

Point(309, 214, 1),

Point(325, 182, 1),

Point(322, 176, 1),

Point(316, 185, 1),

Point(309, 215, 1),

Point(326, 182, 1),

Point(323, 178, 1),

Point(317, 187, 1),

Point(310, 216, 1),

Point(328, 185, 1),

Point(324, 179, 1),

Point(318, 187, 1),

Point(311, 216, 1),

Point(329, 185, 1),

Point(326, 178, 1),

Point(320, 187, 1),

Point(313, 216, 1),

Point(330, 185, 1),

Point(327, 179, 1),

Point(321, 188, 1),

Point(313, 216, 1),

Point(331, 186, 1),

Point(327, 180, 1),

Point(321, 188, 1),

Point(314, 217, 1),

Point(332, 187, 1),

Point(327, 180, 1),

Point(322, 189, 1),

Point(313, 218, 1),

Point(332, 188, 1),

Point(328, 182, 1),

Point(322, 190, 1),

Point(313, 219, 1),

Point(332, 189, 1),

Point(327, 182, 1),

Point(322, 190, 1),

Point(314, 219, 1),

Point(332, 189, 1),

Point(327, 182, 1),

Point(322, 190, 1),

Point(314, 219, 1),

Point(332, 189, 1),

Point(327, 182, 1),

Point(322, 190, 1),

Point(314, 219, 1),

Point(332, 189, 1),

Point(328, 182, 1),

Point(322, 190, 1),

Point(314, 219, 1),

Point(332, 189, 1),

Point(328, 182, 1),

Point(322, 190, 1),

Point(314, 219, 1),

Point(332, 189, 1),

Point(327, 183, 1),

Point(321, 191, 1),

Point(314, 219, 1),

Point(332, 190, 1),

])

Prev_1 = Template('Prev_1' , [

Point(215, 173, 1),

Point(211, 189, 1),

Point(198, 227, 1),

Point(205, 184, 1),

Point(211, 165, 1),

Point(215, 187, 1),

Point(195, 227, 1),

Point(201, 178, 1),

Point(215, 161, 1),

Point(218, 185, 1),

Point(199, 227, 1),

Point(210, 174, 1),

Point(212, 163, 1),

Point(215, 184, 1),

Point(196, 230, 1),

Point(210, 174, 1),

Point(214, 158, 1),

Point(214, 183, 1),

Point(197, 229, 1),

Point(214, 170, 1),

Point(219, 154, 1),

Point(218, 178, 1),

Point(201, 228, 1),

Point(222, 165, 1),

Point(218, 155, 1),

Point(218, 180, 1),

Point(202, 228, 1),

Point(223, 166, 1),

Point(222, 157, 1),

Point(221, 180, 1),

Point(207, 228, 1),

Point(229, 167, 1),

Point(226, 156, 1),

Point(224, 180, 1),

Point(208, 228, 1),

Point(232, 167, 1),

Point(229, 154, 1),

Point(228, 177, 1),

Point(212, 226, 1),

Point(240, 167, 1),

Point(230, 154, 1),

Point(229, 176, 1),

Point(214, 224, 1),

Point(250, 167, 1),

Point(235, 155, 1),

Point(232, 176, 1),

Point(215, 222, 1),

Point(258, 168, 1),

Point(247, 153, 1),

Point(243, 174, 1),

Point(222, 218, 1),

Point(263, 164, 1),

Point(256, 153, 1),

Point(253, 174, 1),

Point(235, 216, 1),

Point(264, 163, 1),

Point(257, 154, 1),

Point(253, 174, 1),

Point(234, 212, 1),

Point(259, 161, 1),

Point(257, 152, 1),

Point(253, 174, 1),

Point(218, 212, 1),

Point(231, 161, 1),

Point(271, 158, 1),

Point(265, 179, 1),

Point(253, 217, 1),

Point(268, 165, 1),

Point(276, 158, 1),

Point(271, 180, 1),

Point(262, 218, 1),

Point(278, 165, 1),

Point(281, 161, 1),

Point(275, 181, 1),

Point(266, 220, 1),

Point(283, 168, 1),

Point(282, 164, 1),

Point(276, 184, 1),

Point(270, 221, 1),

Point(286, 171, 1),

Point(192, 179, 1),

Point(198, 197, 1),

Point(183, 233, 1),

Point(188, 193, 1),

Point(244, 162, 1),

Point(238, 193, 1),

Point(202, 220, 1),

Point(240, 179, 1),

Point(168, 204, 1),

Point(174, 222, 1),

Point(158, 253, 1),

Point(162, 219, 1),

Point(177, 366, 1),

Point(181, 367, 1),

Point(163, 378, 1),

Point(166, 381, 1),

Point(186, 370, 1),

Point(189, 371, 1),

Point(168, 382, 1),

Point(174, 385, 1),

Point(159, 476, 1),

Point(165, 467, 1),

Point(147, 460, 1),

Point(142, 485, 1),

Point(164, 456, 1),

Point(168, 449, 1),

Point(150, 447, 1),

Point(147, 468, 1),

Point(298, 172, 1),

Point(289, 191, 1),

Point(275, 240, 1),

Point(294, 183, 1),

Point(313, 162, 1),

Point(304, 181, 1),

Point(293, 224, 1),

Point(316, 173, 1),

Point(310, 165, 1),

Point(301, 184, 1),

Point(294, 225, 1),

Point(316, 179, 1),

Point(302, 174, 1),

Point(290, 194, 1),

Point(269, 227, 1),

Point(303, 192, 1),

Point(303, 185, 1),

Point(295, 203, 1),

Point(277, 241, 1),

Point(305, 203, 1),

Point(325, 163, 1),

Point(312, 188, 1),

Point(298, 228, 1),

Point(329, 176, 1),

Point(311, 169, 1),

Point(298, 198, 1),

Point(289, 224, 1),

Point(313, 182, 1),

Point(196, 352, 1),

Point(200, 355, 1),

Point(181, 366, 1),

Point(183, 369, 1),

Point(286, 206, 1),

Point(293, 236, 1),

Point(271, 273, 1),

Point(284, 221, 1),

Point(292, 189, 1),

Point(303, 222, 1),

Point(269, 243, 1),

Point(291, 203, 1),

Point(306, 184, 1),

Point(314, 217, 1),

Point(297, 247, 1),

Point(304, 199, 1),

Point(169, 399, 1),

Point(176, 396, 1),

Point(161, 397, 1),

Point(154, 411, 1),

Point(233, 253, 1),

Point(267, 279, 1),

Point(257, 311, 1),

Point(227, 268, 1),

Point(304, 198, 1),

Point(324, 233, 1),

Point(284, 250, 1),

Point(306, 213, 1),

Point(298, 207, 1),

Point(313, 235, 1),

Point(276, 255, 1),

Point(298, 222, 1),

Point(193, 390, 1),

Point(198, 387, 1),

Point(179, 393, 1),

Point(180, 405, 1),

Point(200, 376, 1),

Point(203, 375, 1),

Point(185, 388, 1),

Point(189, 392, 1),

Point(300, 240, 1),

Point(294, 251, 1),

Point(271, 283, 1),

Point(298, 257, 1),

Point(298, 248, 1),

Point(295, 261, 1),

Point(273, 288, 1),

Point(296, 264, 1),

Point(249, 366, 1),

Point(249, 366, 1),

Point(232, 381, 1),

Point(242, 384, 1),

Point(206, 446, 1),

Point(209, 439, 1),

Point(192, 442, 1),

Point(192, 463, 1),

Point(200, 431, 1),

Point(205, 427, 1),

Point(186, 432, 1),

Point(186, 447, 1),

Point(183, 482, 1),

Point(188, 471, 1),

Point(171, 464, 1),

Point(165, 492, 1),

Point(197, 472, 1),

Point(200, 462, 1),

Point(180, 458, 1),

Point(179, 486, 1),

Point(206, 471, 1),

Point(208, 460, 1),

Point(188, 456, 1),

Point(189, 485, 1),

Point(215, 443, 1),

Point(214, 435, 1),

Point(192, 437, 1),

Point(196, 458, 1),

Point(214, 466, 1),

Point(214, 455, 1),

Point(193, 454, 1),

Point(195, 482, 1),

Point(207, 471, 1),

Point(210, 460, 1),

Point(190, 459, 1),

Point(190, 488, 1),

Point(195, 482, 1),

Point(199, 470, 1),

Point(182, 466, 1),

Point(180, 498, 1),

Point(190, 497, 1),

Point(196, 485, 1),

Point(180, 476, 1),

Point(176, 510, 1),

Point(194, 496, 1),

Point(199, 484, 1),

Point(183, 475, 1),

Point(180, 510, 1),

Point(182, 509, 1),

Point(189, 497, 1),

Point(175, 483, 1),

Point(170, 519, 1),

Point(179, 515, 1),

Point(186, 502, 1),

Point(173, 487, 1),

Point(166, 524, 1),

Point(176, 517, 1),

Point(184, 504, 1),

Point(171, 488, 1),

Point(163, 524, 1),

Point(174, 517, 1),

Point(182, 505, 1),

Point(169, 487, 1),

Point(161, 525, 1),

Point(175, 517, 1),

Point(183, 505, 1),

Point(170, 488, 1),

Point(162, 525, 1),

Point(177, 516, 1),

Point(184, 503, 1),

Point(171, 488, 1),

Point(164, 524, 1),

Point(179, 515, 1),

Point(185, 502, 1),

Point(172, 488, 1),

Point(165, 524, 1),

Point(180, 512, 1),

Point(186, 500, 1),

Point(173, 486, 1),

Point(166, 522, 1),

Point(175, 515, 1),

Point(182, 503, 1),

Point(169, 488, 1),

Point(162, 525, 1),

Point(176, 513, 1),

Point(183, 501, 1),

Point(170, 487, 1),

Point(163, 523, 1),

Point(175, 512, 1),

Point(182, 500, 1),

Point(168, 487, 1),

Point(162, 522, 1),

])

Prev_2 = Template('Prev_2' , [

Point(206, 183, 1),

Point(209, 202, 1),

Point(188, 239, 1),

Point(202, 187, 1),

Point(201, 185, 1),

Point(205, 207, 1),

Point(186, 241, 1),

Point(195, 192, 1),

Point(199, 188, 1),

Point(202, 210, 1),

Point(178, 249, 1),

Point(171, 202, 1),

Point(207, 176, 1),

Point(208, 199, 1),

Point(188, 234, 1),

Point(199, 180, 1),

Point(214, 175, 1),

Point(215, 195, 1),

Point(193, 230, 1),

Point(208, 177, 1),

Point(218, 172, 1),

Point(219, 190, 1),

Point(200, 227, 1),

Point(215, 176, 1),

Point(220, 168, 1),

Point(220, 187, 1),

Point(200, 225, 1),

Point(216, 172, 1),

Point(221, 172, 1),

Point(221, 193, 1),

Point(201, 228, 1),

Point(217, 175, 1),

Point(225, 180, 1),

Point(224, 200, 1),

Point(203, 233, 1),

Point(221, 182, 1),

Point(232, 185, 1),

Point(230, 204, 1),

Point(208, 237, 1),

Point(227, 188, 1),

Point(233, 185, 1),

Point(231, 203, 1),

Point(210, 235, 1),

Point(227, 187, 1),

Point(234, 184, 1),

Point(232, 205, 1),

Point(213, 238, 1),

Point(229, 187, 1),

Point(234, 182, 1),

Point(232, 203, 1),

Point(214, 237, 1),

Point(230, 185, 1),

Point(233, 180, 1),

Point(231, 201, 1),

Point(213, 237, 1),

Point(230, 183, 1),

Point(234, 181, 1),

Point(238, 192, 1),

Point(212, 238, 1),

Point(230, 184, 1),

Point(234, 181, 1),

Point(239, 190, 1),

Point(212, 239, 1),

Point(231, 186, 1),

Point(236, 177, 1),

Point(242, 191, 1),

Point(212, 237, 1),

Point(234, 184, 1),

Point(241, 172, 1),

Point(247, 189, 1),

Point(214, 236, 1),

Point(239, 182, 1),

Point(243, 170, 1),

Point(250, 185, 1),

Point(215, 234, 1),

Point(242, 181, 1),

Point(243, 167, 1),

Point(249, 184, 1),

Point(217, 232, 1),

Point(242, 178, 1),

Point(232, 170, 1),

Point(232, 187, 1),

Point(206, 226, 1),

Point(228, 180, 1),

Point(236, 170, 1),

Point(233, 187, 1),

Point(208, 228, 1),

Point(230, 181, 1),

Point(241, 171, 1),

Point(233, 192, 1),

Point(215, 228, 1),

Point(230, 188, 1),

Point(245, 172, 1),

Point(233, 195, 1),

Point(221, 230, 1),

Point(230, 191, 1),

Point(169, 405, 1),

Point(173, 404, 1),

Point(158, 408, 1),

Point(154, 420, 1),

Point(120, 499, 1),

Point(130, 490, 1),

Point(117, 480, 1),

Point(102, 507, 1),

Point(101, 496, 1),

Point(112, 489, 1),

Point(101, 479, 1),

Point(85, 504, 1),

Point(116, 469, 1),

Point(125, 463, 1),

Point(114, 459, 1),

Point(101, 480, 1),

Point(125, 466, 1),

Point(133, 460, 1),

Point(121, 457, 1),

Point(109, 478, 1),

Point(134, 476, 1),

Point(141, 470, 1),

Point(127, 466, 1),

Point(118, 489, 1),

Point(138, 378, 1),

Point(145, 383, 1),

Point(131, 397, 1),

Point(126, 395, 1),

Point(143, 363, 1),

Point(147, 368, 1),

Point(132, 382, 1),

Point(134, 381, 1),

Point(130, 448, 1),

Point(136, 443, 1),

Point(124, 442, 1),

Point(117, 462, 1),

Point(145, 373, 1),

Point(150, 377, 1),

Point(134, 390, 1),

Point(135, 390, 1),

Point(248, 194, 1),

Point(224, 215, 1),

Point(199, 245, 1),

Point(217, 209, 1),

Point(209, 248, 1),

Point(203, 260, 1),

Point(183, 284, 1),

Point(192, 261, 1),

Point(235, 253, 1),

Point(233, 264, 1),

Point(209, 285, 1),

Point(225, 265, 1),

Point(280, 191, 1),

Point(263, 218, 1),

Point(252, 239, 1),

Point(270, 211, 1),

Point(251, 247, 1),

Point(245, 260, 1),

Point(229, 277, 1),

Point(243, 260, 1),

Point(225, 321, 1),

Point(224, 325, 1),

Point(215, 331, 1),

Point(224, 330, 1),

Point(248, 207, 1),

Point(245, 219, 1),

Point(229, 239, 1),

Point(246, 215, 1),

Point(295, 179, 1),

Point(285, 192, 1),

Point(276, 226, 1),

Point(297, 193, 1),

Point(303, 178, 1),

Point(295, 192, 1),

Point(276, 229, 1),

Point(304, 188, 1),

Point(310, 173, 1),

Point(300, 194, 1),

Point(288, 223, 1),

Point(310, 187, 1),

Point(306, 179, 1),

Point(297, 197, 1),

Point(289, 224, 1),

Point(309, 189, 1),

Point(315, 181, 1),

Point(307, 197, 1),

Point(297, 227, 1),

Point(318, 191, 1),

Point(317, 179, 1),

Point(308, 197, 1),

Point(298, 227, 1),

Point(319, 191, 1),

Point(320, 179, 1),

Point(311, 196, 1),

Point(302, 222, 1),

Point(324, 187, 1),

Point(324, 179, 1),

Point(315, 195, 1),

Point(306, 221, 1),

Point(326, 190, 1),

Point(325, 179, 1),

Point(313, 196, 1),

Point(303, 222, 1),

Point(327, 188, 1),

Point(323, 181, 1),

Point(313, 198, 1),

Point(303, 223, 1),

Point(326, 190, 1),

Point(327, 183, 1),

Point(317, 199, 1),

Point(304, 225, 1),

Point(327, 193, 1),

Point(332, 183, 1),

Point(324, 198, 1),

Point(310, 225, 1),

Point(333, 194, 1),

Point(335, 183, 1),

Point(328, 197, 1),

Point(313, 225, 1),

Point(337, 194, 1),

Point(334, 184, 1),

Point(325, 198, 1),

Point(311, 226, 1),

Point(335, 195, 1),

Point(337, 184, 1),

Point(327, 198, 1),

Point(314, 225, 1),

Point(337, 195, 1),

Point(336, 184, 1),

Point(327, 198, 1),

Point(315, 225, 1),

Point(337, 196, 1),

Point(339, 185, 1),

Point(331, 198, 1),

Point(318, 225, 1),

Point(341, 196, 1),

Point(341, 183, 1),

Point(333, 194, 1),

Point(319, 224, 1),

Point(342, 195, 1),

Point(342, 183, 1),

Point(334, 195, 1),

Point(319, 224, 1),

Point(344, 195, 1),

Point(343, 184, 1),

Point(333, 195, 1),

Point(320, 224, 1),

Point(343, 195, 1),

Point(332, 186, 1),

Point(322, 199, 1),

Point(320, 225, 1),

Point(326, 201, 1),

Point(326, 187, 1),

Point(305, 192, 1),

Point(319, 226, 1),

Point(308, 185, 1),

Point(344, 187, 1),

Point(330, 192, 1),

Point(323, 226, 1),

Point(340, 186, 1),

Point(346, 186, 1),

Point(336, 192, 1),

Point(323, 226, 1),

Point(343, 189, 1),

Point(348, 186, 1),

Point(340, 193, 1),

Point(324, 226, 1),

Point(346, 192, 1),

Point(290, 193, 1),

Point(289, 202, 1),

Point(307, 232, 1),

Point(291, 197, 1),

Point(335, 193, 1),

Point(329, 202, 1),

Point(319, 232, 1),

Point(335, 199, 1),

Point(350, 193, 1),

Point(343, 203, 1),

Point(326, 233, 1),

Point(348, 203, 1),

Point(354, 193, 1),

Point(347, 205, 1),

Point(329, 234, 1),

Point(352, 205, 1),

Point(359, 194, 1),

Point(349, 206, 1),

Point(331, 235, 1),

Point(356, 208, 1),

Point(358, 194, 1),

Point(350, 206, 1),

Point(334, 235, 1),

Point(359, 208, 1),

Point(363, 193, 1),

Point(356, 206, 1),

Point(337, 235, 1),

Point(362, 208, 1),

Point(364, 193, 1),

Point(357, 206, 1),

Point(338, 235, 1),

Point(363, 208, 1),

Point(362, 193, 1),

Point(355, 206, 1),

Point(337, 235, 1),

Point(360, 208, 1),

Point(360, 194, 1),

Point(353, 206, 1),

Point(336, 235, 1),

Point(359, 209, 1),

Point(360, 194, 1),

Point(353, 206, 1),

Point(336, 235, 1),

Point(361, 209, 1),

Point(362, 194, 1),

Point(355, 206, 1),

Point(336, 235, 1),

Point(361, 209, 1),

Point(362, 194, 1),

Point(356, 206, 1),

Point(336, 236, 1),

Point(362, 209, 1),

Point(363, 194, 1),

Point(355, 206, 1),

Point(337, 236, 1),

Point(363, 209, 1),

])

UP = Template('UP' , [

Point(185, 164, 1),

Point(190, 177, 1),

Point(167, 203, 1),

Point(175, 168, 1),

Point(180, 157, 1),

Point(184, 170, 1),

Point(160, 196, 1),

Point(170, 160, 1),

Point(180, 153, 1),

Point(184, 166, 1),

Point(161, 192, 1),

Point(171, 155, 1),

Point(181, 151, 1),

Point(185, 165, 1),

Point(161, 191, 1),

Point(172, 153, 1),

Point(182, 148, 1),

Point(186, 162, 1),

Point(162, 188, 1),

Point(173, 150, 1),

Point(182, 146, 1),

Point(186, 160, 1),

Point(162, 186, 1),

Point(173, 148, 1),

Point(182, 144, 1),

Point(186, 158, 1),

Point(162, 184, 1),

Point(173, 145, 1),

Point(183, 142, 1),

Point(187, 156, 1),

Point(163, 181, 1),

Point(174, 144, 1),

Point(183, 140, 1),

Point(187, 154, 1),

Point(164, 179, 1),

Point(175, 142, 1),

Point(183, 139, 1),

Point(187, 153, 1),

Point(164, 177, 1),

Point(174, 140, 1),

Point(183, 136, 1),

Point(188, 150, 1),

Point(164, 175, 1),

Point(174, 137, 1),

Point(182, 133, 1),

Point(187, 147, 1),

Point(164, 171, 1),

Point(173, 134, 1),

Point(183, 130, 1),

Point(187, 144, 1),

Point(164, 169, 1),

Point(174, 131, 1),

Point(182, 127, 1),

Point(187, 141, 1),

Point(164, 165, 1),

Point(173, 128, 1),

Point(182, 124, 1),

Point(187, 138, 1),

Point(164, 161, 1),

Point(173, 125, 1),

Point(181, 121, 1),

Point(186, 134, 1),

Point(164, 157, 1),

Point(172, 122, 1),

Point(181, 117, 1),

Point(186, 131, 1),

Point(164, 154, 1),

Point(172, 118, 1),

Point(180, 110, 1),

Point(185, 125, 1),

Point(164, 149, 1),

Point(172, 112, 1),

Point(179, 106, 1),

Point(184, 121, 1),

Point(164, 145, 1),

Point(171, 109, 1),

Point(178, 103, 1),

Point(182, 118, 1),

Point(163, 143, 1),

Point(170, 106, 1),

Point(177, 99, 1),

Point(180, 115, 1),

Point(162, 139, 1),

Point(169, 102, 1),

Point(176, 95, 1),

Point(179, 112, 1),

Point(162, 136, 1),

Point(169, 99, 1),

Point(177, 92, 1),

Point(180, 110, 1),

Point(162, 133, 1),

Point(169, 95, 1),

Point(177, 89, 1),

Point(180, 108, 1),

Point(162, 131, 1),

Point(169, 93, 1),

Point(177, 85, 1),

Point(180, 104, 1),

Point(161, 128, 1),

Point(169, 88, 1),

Point(177, 84, 1),

Point(180, 102, 1),

Point(161, 127, 1),

Point(169, 87, 1),

Point(177, 79, 1),

Point(180, 98, 1),

Point(160, 123, 1),

Point(169, 82, 1),

Point(178, 76, 1),

Point(180, 94, 1),

Point(160, 121, 1),

Point(169, 78, 1),

Point(178, 75, 1),

Point(180, 93, 1),

Point(160, 119, 1),

Point(169, 78, 1),

Point(178, 74, 1),

Point(180, 91, 1),

Point(160, 118, 1),

Point(169, 76, 1),

Point(178, 73, 1),

Point(180, 90, 1),

Point(160, 117, 1),

Point(169, 76, 1),

Point(178, 70, 1),

Point(180, 87, 1),

Point(160, 114, 1),

Point(169, 73, 1),

Point(178, 66, 1),

Point(180, 83, 1),

Point(160, 110, 1),

Point(169, 68, 1),

Point(178, 63, 1),

Point(180, 80, 1),

Point(160, 107, 1),

Point(169, 65, 1),

Point(178, 61, 1),

Point(180, 77, 1),

Point(160, 105, 1),

Point(169, 63, 1),

Point(178, 57, 1),

Point(180, 73, 1),

Point(160, 102, 1),

Point(168, 58, 1),

Point(177, 54, 1),

Point(180, 70, 1),

Point(160, 99, 1),

Point(168, 55, 1),

Point(177, 50, 1),

Point(180, 67, 1),

Point(160, 97, 1),

Point(168, 51, 1),

Point(177, 46, 1),

Point(180, 62, 1),

Point(160, 92, 1),

Point(168, 46, 1),

Point(177, 43, 1),

Point(180, 59, 1),

Point(160, 90, 1),

Point(168, 44, 1),

Point(177, 41, 1),

Point(180, 57, 1),

Point(160, 88, 1),

Point(167, 41, 1),

Point(177, 38, 1),

Point(180, 54, 1),

Point(160, 84, 1),

Point(167, 38, 1),

Point(177, 37, 1),

Point(179, 53, 1),

Point(160, 84, 1),

Point(167, 37, 1),

Point(177, 35, 1),

Point(179, 51, 1),

Point(160, 82, 1),

Point(167, 35, 1),

Point(177, 33, 1),

Point(179, 49, 1),

Point(159, 81, 1),

Point(166, 34, 1),

Point(176, 33, 1),

Point(178, 50, 1),

Point(159, 80, 1),

Point(166, 35, 1),

Point(176, 33, 1),

Point(178, 50, 1),

Point(159, 79, 1),

Point(165, 34, 1),

Point(175, 32, 1),

Point(178, 49, 1),

Point(159, 78, 1),

Point(165, 34, 1),

Point(175, 32, 1),

Point(177, 49, 1),

Point(159, 78, 1),

Point(165, 34, 1),

Point(175, 32, 1),

Point(177, 50, 1),

Point(159, 79, 1),

Point(165, 34, 1),

Point(175, 32, 1),

Point(177, 49, 1),

Point(159, 78, 1),

Point(164, 33, 1),

Point(175, 32, 1),

Point(177, 49, 1),

Point(159, 78, 1),

Point(164, 33, 1),

])

UP_1 = Template('UP_1' , [

Point(172, 177, 1),

Point(177, 205, 1),

Point(149, 246, 1),

Point(162, 194, 1),

Point(152, 211, 1),

Point(159, 228, 1),

Point(136, 263, 1),

Point(142, 227, 1),

Point(148, 214, 1),

Point(154, 229, 1),

Point(133, 263, 1),

Point(140, 231, 1),

Point(156, 185, 1),

Point(157, 208, 1),

Point(134, 256, 1),

Point(143, 207, 1),

Point(136, 216, 1),

Point(142, 230, 1),

Point(123, 263, 1),

Point(125, 234, 1),

Point(137, 210, 1),

Point(144, 224, 1),

Point(124, 257, 1),

Point(126, 227, 1),

Point(149, 184, 1),

Point(146, 206, 1),

Point(130, 252, 1),

Point(129, 205, 1),

Point(155, 177, 1),

Point(149, 204, 1),

Point(133, 251, 1),

Point(134, 202, 1),

Point(149, 202, 1),

Point(149, 219, 1),

Point(132, 254, 1),

Point(135, 219, 1),

Point(149, 191, 1),

Point(150, 210, 1),

Point(131, 246, 1),

Point(135, 209, 1),

Point(139, 192, 1),

Point(144, 210, 1),

Point(124, 243, 1),

Point(128, 208, 1),

Point(154, 165, 1),

Point(149, 187, 1),

Point(135, 240, 1),

Point(134, 181, 1),

Point(159, 161, 1),

Point(149, 185, 1),

Point(136, 240, 1),

Point(134, 178, 1),

Point(164, 156, 1),

Point(153, 178, 1),

Point(138, 240, 1),

Point(140, 163, 1),

Point(167, 155, 1),

Point(171, 178, 1),

Point(142, 238, 1),

Point(145, 160, 1),

Point(168, 155, 1),

Point(175, 179, 1),

Point(143, 237, 1),

Point(147, 160, 1),

Point(168, 155, 1),

Point(169, 178, 1),

Point(142, 237, 1),

Point(147, 160, 1),

Point(168, 149, 1),

Point(158, 174, 1),

Point(142, 233, 1),

Point(142, 162, 1),

Point(173, 144, 1),

Point(179, 173, 1),

Point(144, 226, 1),

Point(151, 153, 1),

Point(174, 143, 1),

Point(183, 173, 1),

Point(144, 221, 1),

Point(153, 149, 1),

Point(176, 130, 1),

Point(186, 156, 1),

Point(146, 202, 1),

Point(159, 138, 1),

Point(178, 129, 1),

Point(187, 156, 1),

Point(148, 200, 1),

Point(159, 135, 1),

Point(182, 126, 1),

Point(190, 152, 1),

Point(150, 194, 1),

Point(164, 131, 1),

Point(183, 124, 1),

Point(190, 153, 1),

Point(152, 195, 1),

Point(165, 131, 1),

Point(182, 122, 1),

Point(189, 151, 1),

Point(152, 191, 1),

Point(164, 128, 1),

Point(182, 120, 1),

Point(189, 149, 1),

Point(152, 188, 1),

Point(164, 126, 1),

Point(182, 116, 1),

Point(188, 147, 1),

Point(151, 185, 1),

Point(164, 123, 1),

Point(177, 115, 1),

Point(180, 148, 1),

Point(145, 186, 1),

Point(158, 123, 1),

Point(177, 104, 1),

Point(181, 141, 1),

Point(144, 178, 1),

Point(158, 112, 1),

Point(177, 108, 1),

Point(183, 143, 1),

Point(144, 181, 1),

Point(164, 114, 1),

Point(178, 110, 1),

Point(185, 144, 1),

Point(144, 183, 1),

Point(163, 114, 1),

Point(178, 100, 1),

Point(185, 132, 1),

Point(144, 174, 1),

Point(162, 103, 1),

Point(178, 93, 1),

Point(185, 124, 1),

Point(144, 162, 1),

Point(162, 96, 1),

Point(178, 85, 1),

Point(185, 114, 1),

Point(144, 151, 1),

Point(162, 88, 1),

Point(178, 84, 1),

Point(185, 113, 1),

Point(145, 149, 1),

Point(163, 86, 1),

Point(178, 76, 1),

Point(185, 105, 1),

Point(144, 140, 1),

Point(163, 80, 1),

Point(176, 71, 1),

Point(185, 101, 1),

Point(143, 136, 1),

Point(161, 77, 1),

Point(174, 63, 1),

Point(181, 93, 1),

Point(141, 130, 1),

Point(160, 70, 1),

Point(174, 61, 1),

Point(181, 92, 1),

Point(141, 126, 1),

Point(159, 66, 1),

Point(174, 57, 1),

Point(181, 90, 1),

Point(140, 122, 1),

Point(158, 61, 1),

Point(174, 53, 1),

Point(182, 88, 1),

Point(140, 118, 1),

Point(158, 57, 1),

Point(174, 47, 1),

Point(184, 83, 1),

Point(141, 112, 1),

Point(159, 50, 1),

Point(176, 44, 1),

Point(184, 74, 1),

Point(141, 108, 1),

Point(161, 45, 1),

Point(180, 48, 1),

Point(184, 79, 1),

Point(142, 108, 1),

Point(163, 48, 1),

Point(181, 50, 1),

Point(184, 81, 1),

Point(141, 107, 1),

Point(163, 51, 1),

Point(181, 51, 1),

Point(181, 82, 1),

Point(141, 106, 1),

Point(163, 53, 1),

Point(181, 45, 1),

Point(181, 76, 1),

Point(141, 99, 1),

Point(163, 51, 1),

Point(179, 47, 1),

Point(177, 75, 1),

Point(139, 97, 1),

Point(160, 52, 1),

Point(178, 49, 1),

Point(175, 76, 1),

Point(139, 96, 1),

Point(158, 52, 1),

Point(177, 42, 1),

Point(174, 72, 1),

Point(139, 92, 1),

Point(157, 50, 1),

Point(174, 37, 1),

Point(173, 70, 1),

Point(138, 90, 1),

Point(156, 47, 1),

Point(172, 34, 1),

Point(172, 67, 1),

Point(138, 88, 1),

Point(154, 45, 1),

Point(168, 36, 1),

Point(167, 64, 1),

Point(136, 86, 1),

Point(149, 42, 1),

Point(165, 36, 1),

Point(164, 60, 1),

Point(134, 83, 1),

Point(145, 37, 1),

Point(155, 29, 1),

Point(162, 58, 1),

Point(133, 82, 1),

Point(142, 34, 1),

Point(148, 29, 1),

Point(155, 53, 1),

Point(132, 82, 1),

Point(139, 34, 1),

Point(143, 28, 1),

Point(151, 51, 1),

Point(130, 81, 1),

Point(136, 32, 1),

Point(146, 29, 1),

Point(152, 52, 1),

Point(129, 80, 1),

Point(134, 31, 1),

Point(148, 29, 1),

Point(153, 53, 1),

Point(128, 79, 1),

Point(134, 30, 1),

Point(149, 29, 1),

Point(152, 52, 1),

Point(127, 78, 1),

Point(132, 29, 1),

Point(149, 28, 1),

Point(152, 50, 1),

Point(127, 77, 1),

Point(132, 27, 1),

Point(149, 28, 1),

Point(152, 50, 1),

Point(126, 77, 1),

Point(131, 27, 1),

Point(149, 27, 1),

Point(150, 50, 1),

Point(125, 75, 1),

Point(130, 26, 1),

Point(144, 22, 1),

Point(151, 50, 1),

Point(125, 74, 1),

Point(131, 25, 1),

Point(144, 22, 1),

Point(151, 49, 1),

Point(125, 74, 1),

Point(131, 24, 1),

Point(141, 22, 1),

Point(150, 49, 1),

Point(125, 74, 1),

Point(123, 21, 1),

Point(140, 22, 1),

Point(150, 49, 1),

Point(125, 74, 1),

Point(122, 21, 1),

Point(139, 22, 1),

Point(149, 49, 1),

Point(124, 74, 1),

Point(120, 21, 1),

Point(138, 23, 1),

Point(147, 49, 1),

Point(124, 75, 1),

Point(119, 21, 1),

Point(138, 23, 1),

Point(146, 48, 1),

Point(124, 75, 1),

Point(120, 21, 1),

Point(138, 23, 1),

Point(146, 47, 1),

Point(124, 75, 1),

Point(120, 22, 1),

Point(138, 22, 1),

Point(146, 45, 1),

Point(124, 75, 1),

Point(120, 22, 1),

Point(137, 21, 1),

Point(145, 43, 1),

Point(123, 75, 1),

Point(119, 22, 1),

])

UP_2 = Template('UP_2' , [

Point(152, 191, 1),

Point(150, 210, 1),

Point(131, 256, 1),

Point(133, 205, 1),

Point(174, 185, 1),

Point(179, 204, 1),

Point(153, 243, 1),

Point(161, 196, 1),

Point(182, 182, 1),

Point(188, 202, 1),

Point(164, 238, 1),

Point(172, 186, 1),

Point(185, 181, 1),

Point(193, 200, 1),

Point(170, 237, 1),

Point(176, 185, 1),

Point(183, 181, 1),

Point(191, 202, 1),

Point(164, 238, 1),

Point(173, 183, 1),

Point(187, 172, 1),

Point(196, 194, 1),

Point(171, 232, 1),

Point(178, 172, 1),

Point(186, 174, 1),

Point(194, 195, 1),

Point(169, 230, 1),

Point(175, 174, 1),

Point(185, 174, 1),

Point(192, 194, 1),

Point(168, 230, 1),

Point(174, 175, 1),

Point(184, 173, 1),

Point(192, 194, 1),

Point(167, 229, 1),

Point(174, 175, 1),

Point(184, 170, 1),

Point(191, 191, 1),

Point(166, 226, 1),

Point(173, 172, 1),

Point(184, 170, 1),

Point(190, 190, 1),

Point(165, 226, 1),

Point(172, 173, 1),

Point(183, 169, 1),

Point(190, 189, 1),

Point(166, 225, 1),

Point(172, 173, 1),

Point(183, 170, 1),

Point(190, 190, 1),

Point(166, 224, 1),

Point(172, 174, 1),

Point(183, 169, 1),

Point(190, 189, 1),

Point(166, 223, 1),

Point(172, 172, 1),

Point(183, 167, 1),

Point(190, 188, 1),

Point(166, 222, 1),

Point(173, 171, 1),

Point(185, 162, 1),

Point(191, 182, 1),

Point(169, 219, 1),

Point(175, 169, 1),

Point(185, 161, 1),

Point(191, 181, 1),

Point(169, 218, 1),

Point(175, 168, 1),

Point(185, 156, 1),

Point(191, 176, 1),

Point(169, 215, 1),

Point(175, 167, 1),

Point(185, 156, 1),

Point(191, 176, 1),

Point(169, 213, 1),

Point(175, 166, 1),

Point(185, 156, 1),

Point(191, 177, 1),

Point(169, 211, 1),

Point(175, 166, 1),

Point(186, 152, 1),

Point(191, 174, 1),

Point(169, 205, 1),

Point(175, 161, 1),

Point(190, 137, 1),

Point(193, 157, 1),

Point(170, 192, 1),

Point(181, 145, 1),

Point(193, 129, 1),

Point(195, 147, 1),

Point(171, 183, 1),

Point(184, 137, 1),

Point(195, 121, 1),

Point(196, 138, 1),

Point(173, 175, 1),

Point(188, 127, 1),

Point(196, 117, 1),

Point(197, 135, 1),

Point(174, 171, 1),

Point(189, 124, 1),

Point(197, 116, 1),

Point(197, 135, 1),

Point(175, 169, 1),

Point(190, 123, 1),

Point(197, 112, 1),

Point(197, 132, 1),

Point(175, 167, 1),

Point(190, 119, 1),

Point(199, 108, 1),

Point(199, 128, 1),

Point(176, 162, 1),

Point(191, 115, 1),

Point(199, 105, 1),

Point(200, 125, 1),

Point(176, 160, 1),

Point(190, 113, 1),

Point(199, 99, 1),

Point(200, 119, 1),

Point(176, 154, 1),

Point(191, 107, 1),

Point(200, 96, 1),

Point(200, 116, 1),

Point(177, 151, 1),

Point(191, 104, 1),

Point(201, 95, 1),

Point(202, 115, 1),

Point(179, 146, 1),

Point(194, 101, 1),

Point(203, 91, 1),

Point(204, 110, 1),

Point(183, 141, 1),

Point(197, 95, 1),

Point(204, 88, 1),

Point(204, 108, 1),

Point(184, 139, 1),

Point(198, 92, 1),

Point(205, 87, 1),

Point(204, 106, 1),

Point(184, 137, 1),

Point(199, 92, 1),

Point(206, 84, 1),

Point(205, 104, 1),

Point(185, 134, 1),

Point(200, 87, 1),

Point(207, 79, 1),

Point(206, 99, 1),

Point(185, 129, 1),

Point(200, 80, 1),

Point(207, 74, 1),

Point(206, 95, 1),

Point(185, 125, 1),

Point(200, 76, 1),

Point(208, 68, 1),

Point(207, 89, 1),

Point(186, 121, 1),

Point(201, 70, 1),

Point(209, 64, 1),

Point(208, 85, 1),

Point(187, 119, 1),

Point(203, 65, 1),

Point(210, 63, 1),

Point(209, 83, 1),

Point(187, 118, 1),

Point(204, 68, 1),

Point(210, 61, 1),

Point(209, 79, 1),

Point(188, 117, 1),

Point(204, 68, 1),

Point(210, 62, 1),

Point(210, 80, 1),

Point(188, 117, 1),

Point(204, 69, 1),

Point(211, 63, 1),

Point(210, 82, 1),

Point(188, 118, 1),

Point(204, 70, 1),

Point(211, 63, 1),

Point(210, 83, 1),

Point(188, 118, 1),

Point(204, 70, 1),

Point(211, 62, 1),

Point(210, 82, 1),

Point(188, 117, 1),

Point(204, 68, 1),

Point(211, 61, 1),

Point(209, 82, 1),

Point(188, 117, 1),

Point(204, 66, 1),

Point(211, 61, 1),

Point(209, 82, 1),

Point(188, 117, 1),

Point(204, 67, 1),

Point(211, 61, 1),

Point(210, 82, 1),

Point(188, 116, 1),

Point(204, 67, 1),

Point(211, 62, 1),

Point(210, 83, 1),

Point(188, 116, 1),

Point(204, 66, 1),

Point(211, 61, 1),

Point(210, 83, 1),

Point(188, 116, 1),

Point(204, 65, 1),

Point(211, 60, 1),

Point(210, 81, 1),

Point(188, 115, 1),

Point(204, 63, 1),

Point(211, 59, 1),

Point(210, 81, 1),

Point(188, 115, 1),

Point(204, 62, 1),

Point(211, 59, 1),

Point(210, 80, 1),

Point(188, 114, 1),

Point(204, 61, 1),

Point(211, 59, 1),

Point(210, 80, 1),

Point(188, 114, 1),

Point(203, 61, 1),

])



recognizer = Recognizer([Down, Down_1, Down_2, Next, Next_1, Next_2,

                         pause, pause_1, pause_2, Prev, Prev_1, Prev_2,

                         UP, UP_1, UP_2])



def connect_socket(result):



    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as client_socket:

        try:

            client_socket.settimeout(2.0)

            client_socket.connect((GESTURE_SERVER_HOST, GESTURE_SERVER_PORT))

            msg = result if isinstance(result, str) else str(result)

            client_socket.sendall(msg.encode('utf-8'))

            print(f"Gesture message sent: {msg}")

            return True

        except Exception as e:

            print(f"Socket client error: {e}")

            return False





                                                                               

cap = cv2.VideoCapture(0)

framecnt = 0

All_points = []



while cap.isOpened():

    ret, frame = cap.read()

    if not ret:

        break



    frame = cv2.resize(frame, (480, 320))

    framecnt += 1



    try:

        RGB = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

        results = pose.process(RGB)



        if results.pose_landmarks:

            h, w, _ = frame.shape

                                                                                             

            for i in [20, 22, 16, 18]:

                x = int(results.pose_landmarks.landmark[i].x * w)

                y = int(results.pose_landmarks.landmark[i].y * h)

                All_points.append(Point(x, y, 1))



            if framecnt % 71 == 0:

                framecnt = 0

                result = recognizer.recognize(All_points)

                print(f"Gesture recognized: {result}")



                if result:

                    connected = connect_socket(str(result))

                    if not connected:

                        print("Warning: Could not send gesture to gesture listener.")



                                                                          

                All_points = All_points[-int(len(All_points) * 0.2):]



    except Exception as e:

        print(f"Processing error: {e}")



    cv2.imshow('Output', frame)



    if cv2.waitKey(1) & 0xFF == ord('q'):

        break



cap.release()

cv2.destroyAllWindows()

