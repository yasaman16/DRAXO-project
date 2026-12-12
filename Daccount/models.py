from django.db import models
from django.contrib.auth.models import AbstractUser
from django.utils.functional import cached_property
from .player import COMIC_AVATARS, DRAXO_RANKS, AvatarColor, PlayerAvatar, PlayerGame, PlayerRank

class CustomUser(AbstractUser):
    @cached_property
    def display_rank(self):
        if self.player_game == PlayerGame.DRAXO:
            from .loyalty import draxo_rank
            return draxo_rank(self)
        return self.player_rank

    @property
    def display_rank_label(self):
        if self.player_game == PlayerGame.DRAXO:
            return dict(DRAXO_RANKS)[self.display_rank]
        return self.get_player_rank_display()

    phone_number = models.CharField(max_length=11, blank=True, null=True)
    player_game = models.CharField(max_length=20, choices=PlayerGame.choices, blank=True, default='')
    player_name = models.CharField(max_length=40, blank=True, default='')
    player_rank = models.CharField(max_length=20, choices=PlayerRank.choices, blank=True, default='')
    player_avatar = models.CharField(
        max_length=20, choices=PlayerAvatar.choices + [choice for pack in COMIC_AVATARS.values() for choice in pack],
        blank=True, default='',
    )
    player_avatar_color = models.CharField(max_length=12, choices=AvatarColor.choices, blank=True, default='')
    
    USER_TYPES = (
        ('customer', 'مشتری'),
        ('admin', 'مدیر'),
    )
    user_type = models.CharField(
        max_length=20, 
        choices=USER_TYPES, 
        default='customer'
    )

    def __str__(self):
        return self.username
