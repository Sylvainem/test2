import streamlit as st


class Hero:
    game_world: str = "艾爾登大陸"
    name: str
    title: str
    level: int
    hp: int
    max_hp: int
    experience: int

    def __init__(
        self,
        name: str,
        title: str,
        level: int,
        hp: int,
        max_hp: int,
        experience: int,
    ) -> None:
        self.name = name
        self.title = title
        self.level = level
        self.hp = hp
        self.max_hp = max_hp
        self.experience = experience


class Warrior(Hero):
    attack_power: int
    defense: int

    def __init__(
        self,
        name: str,
        title: str,
        level: int,
        hp: int,
        max_hp: int,
        experience: int,
        attack_power: int,
        defense: int,
    ) -> None:
        super().__init__(name, title, level, hp, max_hp, experience)
        self.attack_power = attack_power
        self.defense = defense


class Mage(Hero):
    magic_power: int
    speed: int
    mp: int
    max_mp: int

    def __init__(
        self,
        name: str,
        title: str,
        level: int,
        hp: int,
        max_hp: int,
        experience: int,
        magic_power: int,
        speed: int,
        mp: int,
        max_mp: int,
    ) -> None:
        super().__init__(name, title, level, hp, max_hp, experience)
        self.magic_power = magic_power
        self.speed = speed
        self.mp = mp
        self.max_mp = max_mp


st.set_page_config(
    page_title="英雄總覽｜冒險者公會",
    page_icon=":material/shield:",
    layout="wide",
)

warrior = Warrior(
    "亞瑟",
    "聖殿騎士 · 前線守護",
    level=24,
    hp=120,
    max_hp=140,
    experience=72,
    attack_power=25,
    defense=18,
)
mage = Mage(
    "莉亞",
    "星辰術士 · 遠程支援",
    level=21,
    hp=88,
    max_hp=100,
    experience=46,
    magic_power=32,
    speed=21,
    mp=88,
    max_mp=100,
)

with st.container(horizontal=True, vertical_alignment="center"):
    _ = st.caption("ADVENTURERS GUILD · DASHBOARD")
    _ = st.badge(
        "展示模式 · 範例資料",
        icon=":material/auto_awesome:",
        color="primary",
    )

_ = st.title("英雄總覽", anchor=False)
_ = st.caption("整裝待發，下一場冒險即將開始。")

_ = st.subheader("公會概況", anchor=False)
overview = st.columns(4, gap="medium")
guild_metrics = [
    ("隊伍成員", "02", "全員狀態良好"),
    ("今日任務", "03", "1 項進行中"),
    ("累積戰力", "2,840", "較上週 +12%"),
    ("公會評級", "A", "新銳冒險者"),
]
for column, (label, value, note) in zip(overview, guild_metrics):
    with column:
        _ = st.metric(label, value, note, border=True)

with st.container(horizontal=True, vertical_alignment="center"):
    _ = st.subheader("隊伍小隊", anchor=False)
    _ = st.caption("本日狀態 · 09:41 更新")

warrior_column, mage_column = st.columns(2, gap="medium")

with warrior_column:
    with st.container(border=True):
        hero_heading, level_column = st.columns([1, 0.18], vertical_alignment="center")
        with hero_heading:
            _ = st.badge("WARRIOR · 戰士", icon=":material/shield:", color="orange")
            _ = st.subheader(warrior.name, anchor=False)
            _ = st.caption(warrior.title)
        with level_column:
            _ = st.badge(f"LV. {warrior.level}", color="orange")

        hp_label, hp_value = st.columns([1, 0.2], vertical_alignment="center")
        with hp_label:
            _ = st.caption("生命值 HP")
        with hp_value:
            _ = st.caption(f"{warrior.hp} / {warrior.max_hp}")
        _ = st.progress(warrior.hp / warrior.max_hp)

        stats = st.columns(3)
        with stats[0]:
            _ = st.caption(f":material/swords: 攻擊 **{warrior.attack_power}**")
        with stats[1]:
            _ = st.caption(f":material/shield: 防禦 **{warrior.defense}**")
        with stats[2]:
            _ = st.caption(f":material/star: 經驗 **{warrior.experience}%**")

with mage_column:
    with st.container(border=True):
        hero_heading, level_column = st.columns([1, 0.18], vertical_alignment="center")
        with hero_heading:
            _ = st.badge("MAGE · 法師", icon=":material/auto_awesome:", color="violet")
            _ = st.subheader(mage.name, anchor=False)
            _ = st.caption(mage.title)
        with level_column:
            _ = st.badge(f"LV. {mage.level}", color="violet")

        mp_label, mp_value = st.columns([1, 0.2], vertical_alignment="center")
        with mp_label:
            _ = st.caption("魔力值 MP")
        with mp_value:
            _ = st.caption(f"{mage.mp} / {mage.max_mp}")
        _ = st.progress(mage.mp / mage.max_mp)

        stats = st.columns(3)
        with stats[0]:
            _ = st.caption(f":material/flare: 魔攻 **{mage.magic_power}**")
        with stats[1]:
            _ = st.caption(f":material/bolt: 速度 **{mage.speed}**")
        with stats[2]:
            _ = st.caption(f":material/star: 經驗 **{mage.experience}%**")

_ = st.subheader("今日任務", anchor=False)
mission_column, activity_column = st.columns([1.2, 1], gap="medium")

with mission_column:
    with st.container(border=True):
        _ = st.badge("進行中", icon=":material/schedule:", color="primary")
        _ = st.markdown("**探索暮色森林**")
        _ = st.caption("與隊伍一同完成區域探索，收集冒險者公會徽章。")
        _ = st.progress(0.65, text="任務進度　65%")

with activity_column:
    with st.container(border=True):
        _ = st.subheader("小隊動態", icon=":material/history:")
        _ = st.caption(":material/check_circle:　亞瑟完成每日訓練 · 09:20")
        _ = st.caption(":material/auto_awesome:　莉亞習得新技能「星光護盾」· 08:45")
