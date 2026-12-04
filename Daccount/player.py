from django.db import models


class PlayerGame(models.TextChoices):
    CODM = 'codm', 'Call of Duty: Mobile'
    ROYALE = 'royale', 'Clash Royale'
    FIRE = 'fire', 'Free Fire'
    PUBG = 'pubg', 'PUBG Mobile'
    DRAXO = 'draxo', 'دراکسو'


class PlayerRank(models.TextChoices):
    ROOKIE = 'rookie', 'Rookie'
    VETERAN = 'veteran', 'Veteran'
    ELITE = 'elite', 'Elite'
    PRO = 'pro', 'Pro'
    MASTER = 'master', 'Master'
    GRANDMASTER = 'grandmaster', 'Grandmaster'
    LEGENDARY = 'legendary', 'Legendary'
    CHALLENGER_I = 'challenger-1', 'Challenger I'
    CHALLENGER_II = 'challenger-2', 'Challenger II'
    CHALLENGER_III = 'challenger-3', 'Challenger III'
    MASTER_I = 'master-1', 'Master I'
    MASTER_II = 'master-2', 'Master II'
    MASTER_III = 'master-3', 'Master III'
    CHAMPION = 'champion', 'Champion'
    GRAND_CHAMPION = 'grand-champion', 'Grand Champion'
    ROYAL_CHAMPION = 'royal-champion', 'Royal Champion'
    ULTIMATE_CHAMPION = 'ultimate-champion', 'Ultimate Champion'
    FIRE_BRONZE = 'fire-bronze', 'Bronze'
    FIRE_SILVER = 'fire-silver', 'Silver'
    FIRE_GOLD = 'fire-gold', 'Gold'
    FIRE_PLATINUM = 'fire-platinum', 'Platinum'
    FIRE_DIAMOND = 'fire-diamond', 'Diamond'
    FIRE_HEROIC = 'fire-heroic', 'Heroic'
    PUBG_BRONZE = 'pubg-bronze', 'Bronze'
    PUBG_SILVER = 'pubg-silver', 'Silver'
    PUBG_GOLD = 'pubg-gold', 'Gold'
    PUBG_PLATINUM = 'pubg-platinum', 'Platinum'
    PUBG_DIAMOND = 'pubg-diamond', 'Diamond'
    PUBG_CROWN = 'pubg-crown', 'Crown'
    PUBG_ACE = 'pubg-ace', 'Ace'
    PUBG_ACE_MASTER = 'pubg-ace-master', 'Ace Master'
    PUBG_ACE_DOMINATOR = 'pubg-ace-dominator', 'Ace Dominator'
    PUBG_CONQUEROR = 'pubg-conqueror', 'Conqueror'


class PlayerAvatar(models.TextChoices):
    DIAMOND = 'diamond', 'عقاب'
    STAR = 'star', 'مشت طلایی'
    CROSS = 'cross', 'کوسه'
    SHIELD = 'shield', 'ربات'
    KNIGHT = 'knight', 'شوالیه'
    ARCHER_QUEEN = 'archer-queen', 'ملکه کماندار'
    HOG_RIDER = 'hog-rider', 'هاگ رایدر'
    MINI_PEKKA = 'mini-pekka', 'مینی پکا'
    BABY_DRAGON = 'baby-dragon', 'بچه اژدها'
    PRINCESS = 'princess', 'پرنسس'
    BANDIT = 'bandit', 'راهزن'
    MEGA_KNIGHT = 'mega-knight', 'مگا نایت'
    ELECTRO_WIZARD = 'electro-wizard', 'جادوگر برقی'
    SKELETON_KING = 'skeleton-king', 'شاه اسکلت‌ها'
    KELLY = 'kelly', 'کلی'
    RIN = 'rin', 'رین'
    NERO = 'nero', 'نرو'
    MOCO = 'moco', 'موکو'
    PUBG_HELMET_BRONZE = 'pubg-helmet-bronze', 'کلاه برنزی'
    PUBG_HELMET_SILVER = 'pubg-helmet-silver', 'کلاه نقره‌ای'
    PUBG_HELMET_JADE = 'pubg-helmet-jade', 'کلاه یشمی'
    PUBG_HELMET_GOLD = 'pubg-helmet-gold', 'کلاه طلایی'


DRAXO_RANKS = (
    ('draxo-steel', 'فولادی'),
    ('draxo-ice', 'آبی یخی'),
    ('draxo-royal', 'آبی سلطنتی'),
    ('draxo-emerald', 'سبز زمردی'),
    ('draxo-violet', 'بنفش'),
    ('draxo-pink', 'صورتی'),
    ('draxo-ruby', 'یاقوتی'),
    ('draxo-gold', 'طلایی و بنفش'),
)

PLAYER_RANKS = {
    PlayerGame.CODM: PlayerRank.choices[:7],
    PlayerGame.ROYALE: PlayerRank.choices[7:17],
    PlayerGame.FIRE: PlayerRank.choices[17:23],
    PlayerGame.PUBG: PlayerRank.choices[23:],
}
PLAYER_AVATARS = {
    PlayerGame.CODM: PlayerAvatar.choices[:4],
    PlayerGame.ROYALE: PlayerAvatar.choices[4:14],
    PlayerGame.FIRE: PlayerAvatar.choices[14:18],
    PlayerGame.PUBG: PlayerAvatar.choices[18:],
}
