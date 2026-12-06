"""Captions and edit points for the 神秘复苏 visual recap."""


def scene(scene_id, chapter, title, duration, captions, *sounds):
    return {
        "id": scene_id,
        "chapter": chapter,
        "title": title,
        "duration": duration,
        "captions": captions.split("|"),
        "sound": sounds,
    }


SCHOOL = "七中敲门"
CITY = "大昌封城"
SURVIVAL = "灵异蔓延"
POST = "鬼邮局"
OLD_ERA = "民国旧案"
WAR = "幽灵船"
END = "六十年后"
CHAPTERS = (SCHOOL, CITY, SURVIVAL, POST, OLD_ERA, WAR, END)


SCENES = [
    scene("intro", SCHOOL, "", 2, "", (0.16, "knock"), (0.91, "knock"), (1.23, "knock")),
    scene("paper", SCHOOL, "人皮纸", 4.5, "我叫杨间，\n当你看到这句话的时候我已经死了", (0.14, "paper")),
    scene("forum", SCHOOL, "一段敲门录音", 4.25, "晚自习前，高三学生杨间\n在论坛里听到一段敲门录音。", (0.6, "pulse"), (2.12, "knock"), (2.83, "knock"), (3.14, "knock")),
    scene("blackboard", SCHOOL, "临时讲课", 5.25, "周正写下三条规律。\n那阵敲门声，又响了。", (0.46, "cut"), (2.24, "cut"), (4.04, "knock")),
    scene("school", SCHOOL, "鬼域", 5.5, "七中陷入鬼域。\n周正死后，鬼婴逃走。|杨间睁开鬼眼，\n带张伟和几名同学逃出学校。", (1.82, "pulse")),
    scene("market", CITY, "第二只鬼", 3.75, "鬼眼迟早会复苏。\n杨间在商场抓住了无头鬼影。", (2.12, "latch")),
    scene("village", CITY, "黄岗村", 4.25, "进村的人一落单就会出事。\n线索指向灵堂里的一口鬼棺。", (0.85, "soil"), (3.0, "pulse")),
    scene("coffin", CITY, "回棺", 4.25, "冯全占着鬼棺，厉鬼进不去。\n杨间让鬼影和鬼眼互相牵制。", (2.11, "latch")),
    scene("hunger", CITY, "饿死鬼", 5.25, "逃出七中的鬼婴长大了。\n大昌市被阴霾封住。|赵开明想复活家人，\n暗中与许愿鬼做了交易。", (0.62, "pulse"), (3.37, "windup")),
    scene("mirror", CITY, "镜前赌局", 7.75, "鬼影快要复苏。\n杨间按人皮纸的指引，在鬼镜前上吊。|鬼镜要复活他，鬼影要夺走身体。\n两者僵住，杨间活了下来。", (1.25, "glass"), (3.85, "pulse"), (6.87, "glass")),
    scene("rewind", CITY, "倒退四十分钟", 5, "关押眼看就要成功。\n许愿鬼却把时间拨回四十分钟前。", (1.6, "rewind"), (3.18, "keys")),
    scene("nail", CITY, "千米之外", 5.75, "王小明指出重启的范围。\n杨间把鬼域拉成一线。|一枚棺材钉从范围外飞入，\n饿死鬼终于被钉住。", (4.02, "impact"), (4.76, "chime")),
    scene("bus", SURVIVAL, "灵异公交车", 4.25, "驾驶座上的人早就死了。\n公交车还在往前开。", (0.47, "brake"), (1.29, "pulse")),
    scene("bus_stop", SURVIVAL, "熄火", 3.25, "电子屏数的是鬼。\n车一熄火，活人厉鬼都得下车。", (1.12, "bell"), (2.38, "cut")),
    scene("hotel", SURVIVAL, "凯撒大酒店", 4.75, "为找赵磊，杨间追进酒店。\n走廊里的脚印会引来柴刀。", (0.72, "pulse"), (3.74, "cut")),
    scene("training", SURVIVAL, "鬼差与鬼画", 4, "总部研究的鬼棺失控。\n只能引来鬼画，牵制复苏的鬼差。", (0.86, "latch"), (2.34, "paper")),
    scene("scissors", SURVIVAL, "朋友圈的袭击", 3.75, "朋友圈的方世明用鬼剪刀，\n隔空袭击杨间。", (1.68, "cut"), (2.96, "windup")),
    scene("music_box", SURVIVAL, "八音盒", 5.25, "杨间靠八音盒撑过袭击。\n曲子一停，诅咒就会兑现。", (0.17, "windup"), (0.69, "chime"), (1.29, "chime"), (2.12, "chime"), (4.28, "cut")),
    scene("post", POST, "必须送达", 3.5, "鬼邮局把活人变成信使。\n杨间接下了第一封信。", (0.44, "paper"), (2.09, "latch")),
    scene("graveyard", POST, "福寿园", 3.75, "能转移伤害的叶真找上杨间。\n杨间用棺材钉制住了他。", (2.01, "impact")),
    scene("room301", POST, "三〇一室", 4.5, "送信途中，杨间碰上来自过去的孟小董。\n他补全鬼影，再开八音盒。", (0.68, "latch"), (3.04, "windup")),
    scene("newspaper", POST, "我是谁", 5, "鬼影替他承受诅咒。\n醒来的杨间认不出自己。|直到有人喊出他的名字，\n记忆才一点点回来。", (0.78, "paper"), (3.63, "pulse")),
    scene("house", POST, "古宅七日", 4.5, "鬼邮局派来一封新信。\n想送达，先在古宅熬过七天。", (0.42, "latch"), (2.56, "bell")),
    scene("feast", POST, "第五日 · 鬼宴", 4.5, "宾客不断涌进古宅。\n几碗白饭，只能拖延片刻。", (0.53, "soil"), (1.69, "pulse"), (3.38, "pulse")),
    scene("borrow", POST, "第六日 · 出殡", 6.5, "出殡的路被堵住。\n杨间借用棺中张洞的尸身。|鬼群让出一条路。\n他们终于把棺材送下了葬。", (1.87, "latch"), (3.92, "impact"), (5.43, "soil")),
    scene("black_letter", POST, "信使任务结束", 4, "孙瑞撕开黑信，接管邮局。\n信使终于能摆脱送信的任务。", (1.69, "paper"), (2.65, "cut")),
    scene("lake", OLD_ERA, "侵入记忆的水", 4.5, "鬼湖能淹进记忆。\n杨间用父亲留下的鬼梦夺取湖水。", (0.84, "tide"), (2.29, "pulse")),
    scene("painting", OLD_ERA, "桃源计划", 5.75, "张羡光想把所有人迁入鬼画避难。|杨间阻止了桃源计划。\n鬼画最终由何月莲驾驭。", (0.7, "paper"), (3.16, "glass")),
    scene("fleet", WAR, "方舟计划", 4.25, "国王组织袭杀总部队长，\n准备让满载厉鬼的幽灵船靠岸。", (0.56, "tide"), (2.67, "bell")),
    scene("sea_walk", WAR, "李军与阿红", 5.75, "李军拼掉一位国王，\n拖着失控的厉鬼走进大海。|阿红也没能走出这一战。", (0.89, "tide"), (2.77, "soil"), (3.94, "tide")),
    scene("collision", WAR, "公交撞船", 4.75, "那辆灵异公交车又出现了。\n这一次，杨间开着它撞向幽灵船。", (0.68, "brake"), (2.52, "impact")),
    scene("rudder", WAR, "秦老的落幕", 6.5, "船长被引入古宅。\n张洞抹去它的外形，露出船舵。|秦老接手，把船开出了现实。\n国王组织覆灭。", (1.93, "cut"), (4.46, "tide"), (5.49, "bell")),
    scene("seal", END, "隔绝阴阳路", 5, "杨间和张羡光封住通往灵异的路，\n为人间争来六十年。", (1.10, "latch"), (2.31, "pulse"), (3.85, "pulse")),
    scene("playground", END, "最后一次回七中", 7.25, "杨间带鬼童走进金像里的七中。\n这里还有一场赌局。|谁活着出来，谁就要遵守一条规律。\n有人呼名，就现身救人。", (1.07, "pulse"), (4.63, "chime")),
    scene("thaw", END, "封锁失效", 3.5, "六十年后，封锁失效。\n鬼雾再次漫过大昌。", (0.48, "tide"), (1.64, "pulse")),
    scene("name", END, "杨戬", 5.5, "记者贺峰喊出那个名字。\n金光穿过整座城市。", (2.15, "chime"), (2.49, "chime"), (3.28, "chime")),
    scene("arcade", END, "最后一局", 6.25, "张伟老了。\n故人还是陪他开了最后一局。|旧网吧的灯一盏盏熄灭。\n这次，张伟没有留下来。", (0.76, "keys"), (2.54, "keys"), (4.50, "cut")),
    scene("temple", END, "门后的七分钟", 6.75, "王珊珊在庙里试探来人的身份。\n鬼童听她的话，杨间会保护她。|七分钟后，杨戬独自走出小庙。", (0.4, "latch"), (4.58, "cut")),
    scene("outro", END, "", 3.75, "走出那扇门的人，还是杨间吗？", (0.86, "knock"), (2.58, "chime")),
]
