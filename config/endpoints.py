REGISTER = "/register"
LOGIN = "/login"
LOGOUT = "/logout"
REFRESH_TOKENS = "/refresh-tokens"
CONFIRM_EMAIL = "/confirm"

USERS = "/user"
CURRENT_USER = f"{USERS}/me"
USER_BY_ID = f"{USERS}/{{user_id}}"

MOVIES = "/movies"
MOVIE_BY_ID = f"{MOVIES}/{{movie_id}}"

GENRES = "/genres"
GENRE_BY_ID = f"{GENRES}/{{genre_id}}"

CREATE_PAYMENT = "/create"
MY_PAYMENTS = "/user"
USER_PAYMENTS = f"{MY_PAYMENTS}/{{user_id}}"
ALL_PAYMENTS = "/find-all"
