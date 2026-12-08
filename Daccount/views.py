
from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView
from django.shortcuts import redirect, render
from django.urls import reverse
from django.views.decorators.http import require_POST

from Dorder.models import Order
from .forms import LoginForm, PlayerForm, SignUpForm
from .player import DRAXO_RANKS, PlayerGame

def signup_view(request):
    if request.user.is_authenticated:
        return redirect('Daccount:profile')
    if request.method == 'POST':
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "حساب با موفقیت ساخته شد!")
            return redirect('Daccount:profile')
    else:
        game = request.GET.get('game')
        form = SignUpForm(initial={'player_game': game}) if game in PlayerGame.values else None
    return render(request, 'Daccount/signup.html', {'form': form, 'games': PlayerGame})


class PlayerLoginView(LoginView):
    def get_default_redirect_url(self):
        if self.request.user.player_game:
            return redirect('Daccount:profile').url
        return super().get_default_redirect_url()


login_view = PlayerLoginView.as_view(
    template_name='Daccount/login.html',
    authentication_form=LoginForm,
    next_page='Dpages:home',
)

@require_POST
def logout_view(request):
    logout(request)
    return redirect('Dpages:home')

@login_required
@require_POST
def edit_player_view(request):
    form = PlayerForm(request.POST, instance=request.user)
    if form.is_valid():
        player = form.save(commit=False)
        player.player_avatar_color = form.cleaned_data['player_avatar_color']
        player.save(update_fields=PlayerForm.Meta.fields)
        return redirect('Daccount:profile')
    # ModelForm validation can change its instance even when the form is invalid.
    request.user.refresh_from_db(fields=PlayerForm.Meta.fields)
    return profile_view(request, player_form=form)


@login_required
def profile_view(request, player_form=None):
    orders = Order.objects.filter(user=request.user).exclude(status='cart').order_by('-created_at')
    products_url = reverse('Dstore:store_home')
    shop = request.GET.get('shop')
    product_sections = {
        'call-of-duty-mobile': 'cod-products',
        'pubg-mobile': 'pubg-products',
        'free-fire': 'fire-products',
        'clash-royale': 'royale-products',
    }
    if shop in product_sections:
        products_url = reverse(
            'Dstore:category_detail', args=[shop], fragment=product_sections[shop],
        )
    game = request.GET.get('game')
    choosing_game = game in PlayerGame.values
    if player_form is None:
        initial = {}
        if choosing_game and game != request.user.player_game:
            initial = {
                'player_game': game, 'player_name': '', 'player_rank': '',
                'player_avatar': '', 'player_avatar_color': '',
            }
        player_form = PlayerForm(instance=request.user, initial=initial)
    context = {
        'card_game': request.user.player_game,
        'card_game_label': request.user.get_player_game_display(),
        'card_rank': request.user.display_rank,
        'card_rank_label': request.user.display_rank_label,
        'orders': orders,
        'products_url': products_url,
        'player_form': player_form,
        'games': PlayerGame,
        'choosing_game': choosing_game,
    }
    if request.user.is_staff:
        context['rank_previews'] = DRAXO_RANKS
        preview = request.GET.get('preview_rank')
        if preview in dict(DRAXO_RANKS):
            context.update(
                card_game=PlayerGame.DRAXO,
                card_game_label=PlayerGame.DRAXO.label,
                card_rank=preview,
                card_rank_label=dict(DRAXO_RANKS)[preview],
                preview_rank=True,
            )
    return render(request, 'Daccount/profile.html', context)
