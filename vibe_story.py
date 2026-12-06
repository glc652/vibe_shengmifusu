"""The tighter cut of the visual recap, using the same scene and sound assets."""

from story import SCENES as BASE_SCENES


# Durations are in seconds. Vertical bars separate successive caption beats.
# None keeps the original caption, including the opening quotation.
CUTS = {
    "intro": (1.5, None, ()),
    "paper": (3, None, ("我叫杨间", "已经死了")),
    "forum": (3.25, "前一晚，杨间在论坛听到一段敲门录音。", ("敲门录音",)),
    "blackboard": (4, "周正刚写下三条规律。\n教室外又响起同样的声音。", ("同样的声音",)),
    "school": (4, "周正死后，鬼婴逃出七中。|杨间靠鬼眼带同学逃出鬼域。", ("鬼婴", "鬼眼")),
    "market": (2, "杨间在商场抓住无头鬼影。", ("无头鬼影",)),
    "village": (3, "在黄岗村，落单就会出事。", ("落单",)),
    "coffin": (3, "鬼影与鬼眼互相牵制。\n冯全出棺，厉鬼归位。", ("厉鬼归位",)),
    "hunger": (4.5, "鬼婴长成饿死鬼，大昌封城。|赵开明想靠许愿鬼复活家人。", ("饿死鬼", "许愿鬼")),
    "mirror": (6.5, "人皮纸指向鬼镜。\n杨间决定赌命。|鬼镜要复活他，鬼影要夺走身体。\n两者僵住，杨间活了。", ("鬼镜", "僵住")),
    "rewind": (3.5, "关押眼看要成。\n许愿鬼把时间倒拨四十分钟。", ("四十分钟",)),
    "nail": (4.25, "王小明指出重启的边界。|棺材钉越过边界，封住饿死鬼。", ("重启", "棺材钉")),
    "bus": (3.25, "司机死了，公交车还在开。", ("还在开",)),
    "bus_stop": (2.5, "电子屏数的是鬼。\n车一熄火，人鬼都得下车。", ("熄火",)),
    "hotel": (3.75, "杨间来酒店找赵磊。\n走廊的脚印会引来柴刀。", ("柴刀",)),
    "training": (3.25, "鬼棺失控。\n总部引鬼画牵制鬼差。", ("鬼画牵制鬼差",)),
    "scissors": (2.5, "方世明用鬼剪刀隔空袭击。", ("鬼剪刀",)),
    "music_box": (4.25, "杨间靠八音盒活下来，反击朋友圈。\n曲子一停，诅咒就来。", ("八音盒",)),
    "post": (2.75, "进了鬼邮局，就得替它送信。", ("鬼邮局",)),
    "graveyard": (3, "叶真能转嫁伤害。\n杨间用棺材钉压住了他。", ("叶真",)),
    "room301": (3.25, "孟小董从过去袭来。\n杨间补全鬼影，再开八音盒。", ("从过去袭来",)),
    "newspaper": (4.25, "鬼影替杨间承受诅咒。|有人喊他的名字，\n他才认出了自己。", ("鬼影", "认出了自己")),
    "house": (3.25, "要送达这封信，\n得先在古宅活过七天。", ("活过七天",)),
    "feast": (3.75, "宾客越聚越多。\n几碗白饭，只能拖住厉鬼片刻。", ("白饭",)),
    "borrow": (5.75, "出殡路被堵，杨间借了张洞的尸身。|鬼群让路，棺材终于下葬。", ("张洞", "终于下葬")),
    "black_letter": (3.25, "黑信被撕碎，孙瑞接管邮局。\n信使终于脱身。", ("黑信",)),
    "lake": (3.25, "鬼湖淹进记忆。\n杨间借父亲的鬼梦夺来湖水。", ("鬼梦",)),
    "painting": (4.5, "张羡光想迁众人入鬼画。|计划被阻，何月莲却驾驭了鬼画。", ("张羡光", "何月莲")),
    "fleet": (3.25, "国王组织要把一船厉鬼送进城市。", ("国王组织",)),
    "sea_walk": (4.25, "李军拼掉一位国王，引鬼入海。|他和阿红都留在了这一战。", ("引鬼入海", "阿红")),
    "collision": (3.5, "杨间开着鬼公交，撞向幽灵船。", ("撞向幽灵船",)),
    "rudder": (5, "张洞抹去船长，留下船舵。|秦老接手，把船开出人间。\n国王组织覆灭。", ("船舵", "秦老")),
    "seal": (3.75, "杨间、张羡光封住阴阳路。\n人间得以喘息六十年。", ("阴阳路",)),
    "playground": (5, "七中赌局，杨间和鬼童只能走出一个。|鬼童若赢，会继承杨间的记忆。\n谁赢都得应名救人。", ("七中", "应名救人")),
    "thaw": (2.75, "六十年后，鬼雾再临。", ("六十年后",)),
    "name": (4, "贺峰终于喊出了那个名字。|杨戬。", ("杨戬",)),
    "arcade": (5.25, "六十年后，张伟已满头白发。|他和腿哥打完了最后一局。", ("六十年", "最后一局")),
    "temple": (6, "王珊珊命令来人杀她，试探他的身份。|七分钟后，杨戬独自出庙。", ("试探", "七分钟")),
    "outro": (3, None, ("杨间",)),
}
CAPTION_SPLITS = {"playground": 0.47, "name": 0.65, "temple": 0.67}


def _sound_for(scene, duration):
    if scene["id"] == "intro":
        return ((0.12, "knock"), (0.75, "knock"), (1.03, "knock"))

    # The illustration's flash and strike use these points in normalized time.
    impact_position = {"nail": 0.70, "collision": 0.53}.get(scene["id"])
    ratio = duration / scene["duration"]
    return tuple(
        (round(duration * impact_position if name == "impact" and impact_position is not None else at * ratio, 3), name)
        for at, name in scene.get("sound", ())
    )


def _cut(scene, duration):
    _, captions, keywords = CUTS[scene["id"]]
    return {
        **scene,
        "duration": duration,
        "captions": list(scene["captions"]) if captions is None else captions.split("|"),
        "keywords": keywords,
        "caption_split": CAPTION_SPLITS.get(scene["id"], 0.5),
        "sound": _sound_for(scene, duration),
    }


def _cut_on_beats():
    # A 144 BPM beat occupies exactly ten frames in this 24 fps edit.
    beat_frames = 10
    unrounded = 0.0
    start = 0
    for scene in BASE_SCENES:
        unrounded += CUTS[scene["id"]][0] * 24
        end = round(unrounded / beat_frames) * beat_frames
        yield _cut(scene, (end - start) / 24)
        start = end


SCENES = list(_cut_on_beats())
