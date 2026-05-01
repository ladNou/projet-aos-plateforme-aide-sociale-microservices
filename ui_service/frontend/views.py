from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.conf import settings
import requests
import json

AUTH_SERVICE_URL = 'http://10.41.75.148:8001'
ASSOCIATION_SERVICE_URL = 'http://10.41.75.148:8002'
BENEFICIAIRE_SERVICE_URL = 'http://10.41.75.148:8003'
AIDE_SERVICE_URL = 'http://10.41.75.148:8004'


def get_headers(request):
    """Helper function to get headers with token"""
    token = request.session.get('access_token')
    headers = {'Content-Type': 'application/json'}
    if token:
        headers['Authorization'] = f'Bearer {token}'
    return headers


def get_user_role(request):
    """Get the current user's role from session"""
    user = request.session.get('user', {})
    return user.get('role', 'LECTEUR')


def user_has_permission(request, required_role):
    """Check if user has required role (BIBLIOTHECAIRE or higher)"""
    user_role = get_user_role(request)
    if required_role == 'BIBLIOTHECAIRE':
        return user_role == 'BIBLIOTHECAIRE' or user_role == 'ADMIN'
    return True


def home(request):
    return render(request, 'home.html')


def login_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        
        try:
            response = requests.post(f'{AUTH_SERVICE_URL}/api/auth/login/', json={
                'username': username,
                'password': password
            })
            
            if response.status_code == 200:
                data = response.json()
                request.session['access_token'] = data['access']
                request.session['refresh_token'] = data['refresh']
                request.session['user'] = data['user']
                
                from django.contrib.auth.models import User
                user, created = User.objects.get_or_create(username=username)
                login(request, user)
                
                messages.success(request, f'Bienvenue {data["user"]["username"]} !')
                return redirect('home')
            else:
                messages.error(request, 'Identifiants invalides')
        except Exception as e:
            messages.error(request, f'Erreur de connexion: {e}')
    
    return render(request, 'auth/login.html')


def register_view(request):
    if request.method == 'POST':
        data = {
            'username': request.POST.get('username'),
            'email': request.POST.get('email'),
            'password': request.POST.get('password'),
            'password_confirm': request.POST.get('password_confirm'),
            'nom': request.POST.get('nom', ''),
            'prenom': request.POST.get('prenom', ''),
            'telephone': request.POST.get('telephone', ''),
            'role': request.POST.get('role', 'LECTEUR')
        }
        
        try:
            response = requests.post(f'{AUTH_SERVICE_URL}/api/auth/register/', json=data)
            
            if response.status_code == 201:
                messages.success(request, 'Inscription réussie ! Vous pouvez maintenant vous connecter.')
                return redirect('login')
            else:
                errors = response.json()
                for field, error in errors.items():
                    messages.error(request, f'{field}: {error}')
        except Exception as e:
            messages.error(request, f'Erreur d\'inscription: {e}')
    
    return render(request, 'auth/register.html')


def logout_view(request):
    try:
        refresh_token = request.session.get('refresh_token')
        if refresh_token:
            requests.post(f'{AUTH_SERVICE_URL}/api/auth/logout/', json={'refresh': refresh_token})
    except:
        pass
    
    logout(request)
    request.session.flush()
    messages.success(request, 'Vous avez été déconnecté')
    return redirect('home')


@login_required
def profile(request):
    user_info = request.session.get('user', {})
    return render(request, 'auth/profile.html', {'user': user_info})


# ==================== ASSOCIATION VIEWS ====================

@login_required
def associations_list(request):
    associations = []
    try:
        response = requests.get(f'{ASSOCIATION_SERVICE_URL}/api/associations/', headers=get_headers(request))
        if response.status_code == 200:
            associations = response.json()
    except Exception as e:
        messages.error(request, f'Erreur: {e}')
    return render(request, 'associations/list.html', {'associations': associations})


@login_required
def association_create(request):
    if not user_has_permission(request, 'BIBLIOTHECAIRE'):
        messages.error(request, 'Vous n\'avez pas la permission de créer une association.')
        return redirect('associations')
    
    if request.method == 'POST':
        data = {
            'nom': request.POST.get('nom'),
            'sigle': request.POST.get('sigle', ''),
            'type_association': request.POST.get('type_association'),
            'description': request.POST.get('description', ''),
            'adresse': request.POST.get('adresse', ''),
            'ville': request.POST.get('ville', ''),
            'code_postal': request.POST.get('code_postal', ''),
            'telephone': request.POST.get('telephone', ''),
            'email': request.POST.get('email', ''),
            'site_web': request.POST.get('site_web', ''),
            'num_agrement': request.POST.get('num_agrement'),
            'date_creation': request.POST.get('date_creation'),
            'president_nom': request.POST.get('president_nom'),
            'president_prenom': request.POST.get('president_prenom'),
            'president_telephone': request.POST.get('president_telephone', ''),
            'president_email': request.POST.get('president_email', ''),
        }
        data = {k: v for k, v in data.items() if v}
        
        try:
            response = requests.post(f'{ASSOCIATION_SERVICE_URL}/api/associations/', json=data, headers=get_headers(request))
            if response.status_code == 201:
                messages.success(request, 'Association créée avec succès !')
                return redirect('associations')
            else:
                messages.error(request, f'Erreur: {response.text}')
        except Exception as e:
            messages.error(request, f'Erreur: {str(e)}')
    return render(request, 'associations/create.html')


@login_required
def association_detail(request, id):
    try:
        response = requests.get(f'{ASSOCIATION_SERVICE_URL}/api/associations/{id}/', headers=get_headers(request))
        if response.status_code == 200:
            return render(request, 'associations/detail.html', {'association': response.json()})
        else:
            messages.error(request, 'Association non trouvée')
            return redirect('associations')
    except Exception as e:
        messages.error(request, f'Erreur: {e}')
        return redirect('associations')


@login_required
def association_delete(request, id):
    if not user_has_permission(request, 'BIBLIOTHECAIRE'):
        messages.error(request, 'Vous n\'avez pas la permission de supprimer une association.')
        return redirect('associations')
    
    if request.method == 'POST':
        try:
            response = requests.delete(f'{ASSOCIATION_SERVICE_URL}/api/associations/{id}/', headers=get_headers(request))
            if response.status_code == 204:
                messages.success(request, 'Association supprimée avec succès')
            else:
                messages.error(request, 'Erreur lors de la suppression')
        except Exception as e:
            messages.error(request, f'Erreur: {e}')
    return redirect('associations')


# ==================== BENEFICIAIRE VIEWS ====================

@login_required
def beneficiaires_list(request):
    beneficiaires = []
    try:
        response = requests.get(f'{BENEFICIAIRE_SERVICE_URL}/api/beneficiaires/', headers=get_headers(request))
        if response.status_code == 200:
            beneficiaires = response.json()
    except Exception as e:
        messages.error(request, f'Erreur: {e}')
    return render(request, 'beneficiaires/list.html', {'beneficiaires': beneficiaires})


@login_required
def beneficiaire_create(request):
    if not user_has_permission(request, 'BIBLIOTHECAIRE'):
        messages.error(request, 'Vous n\'avez pas la permission de créer un bénéficiaire.')
        return redirect('beneficiaires')
    
    if request.method == 'POST':
        data = {
            'nom': request.POST.get('nom'),
            'prenom': request.POST.get('prenom'),
            'date_naissance': request.POST.get('date_naissance'),
            'sexe': request.POST.get('sexe'),
            'telephone': request.POST.get('telephone'),
            'adresse': request.POST.get('adresse', ''),
            'ville': request.POST.get('ville'),
            'wilaya': request.POST.get('wilaya'),
            'situation': request.POST.get('situation'),
            'nombre_enfants': request.POST.get('nombre_enfants', 0),
            'nombre_personnes_charge': request.POST.get('nombre_personnes_charge', 1),
            'nationalite': request.POST.get('nationalite', 'Algérienne'),
        }
        data = {k: v for k, v in data.items() if v}
        
        try:
            response = requests.post(f'{BENEFICIAIRE_SERVICE_URL}/api/beneficiaires/', json=data, headers=get_headers(request))
            if response.status_code == 201:
                messages.success(request, 'Bénéficiaire créé avec succès !')
                return redirect('beneficiaires')
            else:
                messages.error(request, f'Erreur: {response.text}')
        except Exception as e:
            messages.error(request, f'Erreur: {str(e)}')
    return render(request, 'beneficiaires/create.html')


@login_required
def beneficiaire_detail(request, id):
    try:
        response = requests.get(f'{BENEFICIAIRE_SERVICE_URL}/api/beneficiaires/{id}/', headers=get_headers(request))
        if response.status_code == 200:
            beneficiaire = response.json()
            
            aides_response = requests.get(f'{AIDE_SERVICE_URL}/api/aides/?beneficiaire_id={id}', headers=get_headers(request))
            if aides_response.status_code == 200:
                all_aides = aides_response.json()
                aides = [aide for aide in all_aides if aide.get('beneficiaire_id') == id]
            else:
                aides = []
            
            return render(request, 'beneficiaires/detail.html', {'beneficiaire': beneficiaire, 'aides': aides})
        else:
            messages.error(request, 'Bénéficiaire non trouvé')
            return redirect('beneficiaires')
    except Exception as e:
        messages.error(request, f'Erreur: {e}')
        return redirect('beneficiaires')


@login_required
def beneficiaire_delete(request, id):
    if not user_has_permission(request, 'BIBLIOTHECAIRE'):
        messages.error(request, 'Vous n\'avez pas la permission de supprimer un bénéficiaire.')
        return redirect('beneficiaires')
    
    if request.method == 'POST':
        try:
            response = requests.delete(f'{BENEFICIAIRE_SERVICE_URL}/api/beneficiaires/{id}/', headers=get_headers(request))
            if response.status_code == 204:
                messages.success(request, 'Bénéficiaire supprimé avec succès')
            else:
                messages.error(request, 'Erreur lors de la suppression')
        except Exception as e:
            messages.error(request, f'Erreur: {e}')
    return redirect('beneficiaires')


@login_required
def beneficiaires_api_list(request):
    try:
        response = requests.get(f'{BENEFICIAIRE_SERVICE_URL}/api/beneficiaires/', headers=get_headers(request))
        if response.status_code == 200:
            return JsonResponse(response.json(), safe=False)
        return JsonResponse([], safe=False)
    except:
        return JsonResponse([], safe=False)


# ==================== AIDE VIEWS ====================

@login_required
def aides_list(request):
    aides = []
    try:
        response = requests.get(f'{AIDE_SERVICE_URL}/api/aides/', headers=get_headers(request))
        if response.status_code == 200:
            aides = response.json()
    except Exception as e:
        messages.error(request, f'Erreur: {e}')
    return render(request, 'aides/list.html', {'aides': aides})


@login_required
def aide_create(request):
    if not user_has_permission(request, 'BIBLIOTHECAIRE'):
        messages.error(request, 'Vous n\'avez pas la permission de créer une aide.')
        return redirect('aides')

    beneficiaires = []
    associations = []
    try:
        ben_response = requests.get(f'{BENEFICIAIRE_SERVICE_URL}/api/beneficiaires/', headers=get_headers(request))
        if ben_response.status_code == 200:
            beneficiaires = ben_response.json()
        assoc_response = requests.get(f'{ASSOCIATION_SERVICE_URL}/api/associations/', headers=get_headers(request))
        if assoc_response.status_code == 200:
            associations = assoc_response.json()
    except:
        pass
    
    if request.method == 'POST':
        data = {
            'titre': request.POST.get('titre'),
            'type_aide': request.POST.get('type_aide'),
            'description': request.POST.get('description', ''),
            'quantite': request.POST.get('quantite'),
            'unite': request.POST.get('unite', ''),
            'priorite': request.POST.get('priorite', 'MOYENNE'),
            'beneficiaire_id': request.POST.get('beneficiaire_id'),
            'association_id': request.POST.get('association_id'),
        }
        data = {k: v for k, v in data.items() if v}
        
        try:
            response = requests.post(f'{AIDE_SERVICE_URL}/api/aides/', json=data, headers=get_headers(request))
            if response.status_code == 201:
                messages.success(request, 'Aide créée avec succès !')
                return redirect('aides')
            else:
                messages.error(request, f'Erreur: {response.text}')
        except Exception as e:
            messages.error(request, f'Erreur: {str(e)}')
    
    return render(request, 'aides/create.html', {'beneficiaires': beneficiaires, 'associations': associations})


# ==================== DON VIEWS ====================

@login_required
def dons_list(request):
    dons = []
    try:
        response = requests.get(f'{AIDE_SERVICE_URL}/api/dons/', headers=get_headers(request))
        if response.status_code == 200:
            dons = response.json()
    except Exception as e:
        messages.error(request, f'Erreur: {e}')
    return render(request, 'dons/list.html', {'dons': dons})


@login_required
def don_create(request):
    if not user_has_permission(request, 'BIBLIOTHECAIRE'):
        messages.error(request, 'Vous n\'avez pas la permission d\'enregistrer un don.')
        return redirect('dons')

    if request.method == 'POST':
        data = {
            'donateur_nom': request.POST.get('donateur_nom'),
            'donateur_prenom': request.POST.get('donateur_prenom', ''),
            'type_don': request.POST.get('type_don'),
            'montant': request.POST.get('montant'),
            'description': request.POST.get('description', ''),
            'donateur_email': request.POST.get('donateur_email', ''),
            'donateur_telephone': request.POST.get('donateur_telephone', ''),
            'donateur_est_anonyme': request.POST.get('donateur_est_anonyme') == 'on',
            'association_id': request.POST.get('association_id'),
        }
        data = {k: v for k, v in data.items() if v}
        
        try:
            response = requests.post(f'{AIDE_SERVICE_URL}/api/dons/', json=data, headers=get_headers(request))
            if response.status_code == 201:
                messages.success(request, 'Don enregistré avec succès !')
                return redirect('dons')
            else:
                messages.error(request, f'Erreur: {response.text}')
        except Exception as e:
            messages.error(request, f'Erreur: {str(e)}')
    return render(request, 'dons/create.html')


# ==================== API ENDPOINTS FOR AJAX ====================

@login_required
def api_approuver_aide(request, id):
    if not user_has_permission(request, 'BIBLIOTHECAIRE'):
        return JsonResponse({'status': 'error', 'message': 'Permission denied'}, status=403)
    if request.method in ['POST', 'PATCH']:
        try:
            response = requests.patch(f'{AIDE_SERVICE_URL}/api/aides/{id}/approuver/', headers=get_headers(request))
            return JsonResponse({'status': 'success' if response.status_code == 200 else 'error'})
        except:
            return JsonResponse({'status': 'error'}, status=500)
    return JsonResponse({'status': 'error'}, status=405)


@login_required
def api_distribuer_aide(request, id):
    if not user_has_permission(request, 'BIBLIOTHECAIRE'):
        return JsonResponse({'status': 'error', 'message': 'Permission denied'}, status=403)
    if request.method in ['POST', 'PATCH']:
        try:
            data = json.loads(request.body) if request.body else {}
            response = requests.patch(f'{AIDE_SERVICE_URL}/api/aides/{id}/distribuer/', json=data, headers=get_headers(request))
            return JsonResponse({'status': 'success' if response.status_code == 200 else 'error'})
        except:
            return JsonResponse({'status': 'error'}, status=500)
    return JsonResponse({'status': 'error'}, status=405)


@login_required
def api_annuler_aide(request, id):
    if not user_has_permission(request, 'BIBLIOTHECAIRE'):
        return JsonResponse({'status': 'error', 'message': 'Permission denied'}, status=403)
    if request.method in ['POST', 'PATCH']:
        try:
            response = requests.patch(f'{AIDE_SERVICE_URL}/api/aides/{id}/annuler/', headers=get_headers(request))
            return JsonResponse({'status': 'success' if response.status_code == 200 else 'error'})
        except:
            return JsonResponse({'status': 'error'}, status=500)
    return JsonResponse({'status': 'error'}, status=405)


@login_required
def api_confirmer_don(request, id):
    if not user_has_permission(request, 'BIBLIOTHECAIRE'):
        return JsonResponse({'status': 'error', 'message': 'Permission denied'}, status=403)
    if request.method in ['POST', 'PATCH']:
        try:
            response = requests.patch(f'{AIDE_SERVICE_URL}/api/dons/{id}/confirmer_reception/', headers=get_headers(request))
            if response.status_code == 200:
                return JsonResponse({'status': 'success', 'message': 'Don confirmé'})
            else:
                return JsonResponse({'status': 'error', 'message': response.text}, status=response.status_code)
        except Exception as e:
            return JsonResponse({'status': 'error', 'message': str(e)}, status=500)
    return JsonResponse({'status': 'error', 'message': 'Method not allowed'}, status=405)


@login_required
def api_affecter_don(request, id):
    if not user_has_permission(request, 'BIBLIOTHECAIRE'):
        return JsonResponse({'status': 'error', 'message': 'Permission denied'}, status=403)
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            beneficiaire_id = data.get('beneficiaire_id')
            
            if not beneficiaire_id:
                return JsonResponse({'error': 'beneficiaire_id requis'}, status=400)
            
            response = requests.post(
                f'{AIDE_SERVICE_URL}/api/dons/{id}/affecter_a_beneficiaire/',
                json={'beneficiaire_id': beneficiaire_id},
                headers=get_headers(request)
            )
            
            if response.status_code == 200:
                return JsonResponse(response.json(), status=200)
            else:
                return JsonResponse({'error': response.text}, status=response.status_code)
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)
    return JsonResponse({'error': 'Method not allowed'}, status=405)


# ==================== DASHBOARD ====================

@login_required
def dashboard(request):
    stats = {
        'total_associations': 0,
        'total_beneficiaires': 0,
        'total_aides': 0,
        'en_attente': 0,
        'approuvees': 0,
        'distribuees': 0,
        'annulees': 0,
        'urgentes': 0,
        'montant_total': 0,
        'par_type': {'ALIMENTAIRE': 0, 'FINANCIERE': 0, 'MEDICALE': 0, 'EDUCATIVE': 0, 'HABITAT': 0, 'VETEMENTS': 0, 'AUTRE': 0},
        'par_statut': {'EN_ATTENTE': 0, 'RECU': 0, 'AFFECTE': 0}
    }
    
    try:
        assoc_response = requests.get(f'{ASSOCIATION_SERVICE_URL}/api/associations/', headers=get_headers(request))
        if assoc_response.status_code == 200:
            stats['total_associations'] = len(assoc_response.json())
    except: pass
    
    try:
        ben_response = requests.get(f'{BENEFICIAIRE_SERVICE_URL}/api/beneficiaires/', headers=get_headers(request))
        if ben_response.status_code == 200:
            stats['total_beneficiaires'] = len(ben_response.json())
    except: pass
    
    try:
        aide_stats = requests.get(f'{AIDE_SERVICE_URL}/api/aides/statistiques/', headers=get_headers(request))
        if aide_stats.status_code == 200:
            data = aide_stats.json()
            stats['total_aides'] = data.get('total_aides', 0)
            stats['en_attente'] = data.get('en_attente', 0)
            stats['approuvees'] = data.get('approuvees', 0)
            stats['distribuees'] = data.get('distribuees', 0)
            stats['annulees'] = data.get('annulees', 0)
            stats['urgentes'] = data.get('urgentes', 0)
            if 'par_type' in data:
                stats['par_type'] = data['par_type']
    except: pass
    
    try:
        don_stats = requests.get(f'{AIDE_SERVICE_URL}/api/dons/statistiques/', headers=get_headers(request))
        if don_stats.status_code == 200:
            data = don_stats.json()
            stats['montant_total'] = data.get('montant_total', 0)
            if 'par_statut' in data:
                stats['par_statut'] = data['par_statut']
    except: pass
    
    return render(request, 'dashboard.html', {'stats': stats})