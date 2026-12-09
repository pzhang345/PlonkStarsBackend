from flask import Blueprint, request, jsonify
from flask_bcrypt import Bcrypt

from models.db import db
from models.user import User
from models.cosmetics import UserCoins, UserCosmetics
from api.account.auth import generate_token,login_required

bcrypt = Bcrypt()
account_bp = Blueprint("account",__name__)

########################################################
#                       AUTH                           #
########################################################
@account_bp.route("/register", methods=["POST"])
def register():
    data = request.get_json()
    username = data.get("username")
    password = data.get("password")

    existing_user = User.query.filter_by(username=username).first()
    if existing_user:
        return jsonify({"error": "Username already exists"}), 400

    hashed_password = bcrypt.generate_password_hash(password).decode("utf-8")

    new_user = User(username=username, password=hashed_password)
    db.session.add(new_user)
    db.session.flush()
    
    new_cosmetics = UserCosmetics(user_id=new_user.id)
    db.session.add(new_cosmetics)
    
    coins = UserCoins(user_id=new_user.id, coins=0)
    db.session.add(coins)
    db.session.commit()

    return jsonify({"message": "User registered successfully"}), 200

@account_bp.route("/login", methods=["POST"])
def login():
    data = request.get_json()
    username = data.get("username")
    password = data.get("password")

    user = User.query.filter_by(username=username).first()

    if user and bcrypt.check_password_hash(user.password, password):
        # Generate JWT token if credentials are valid
        token = generate_token(user)
        return jsonify({
            "message": "Login successful",
            "token": token
        }), 200
    else:
        return jsonify({"error": "Invalid credentials"}), 401
    
# Delete account route
@account_bp.route("/delete", methods=["DELETE"])
@login_required()
def delete_account(user):
    # Delete the user from the database
    db.session.delete(user)
    db.session.commit()
    return jsonify({"message": "Account deleted successfully"}), 200


@account_bp.route("/user", methods=["GET"])
@login_required()
def get_user(user):
    return jsonify({"user":user.username}), 200

@account_bp.route("/profile",methods=["GET"])
@login_required()
def get_profile(user):
    # add some more functionality later
    # ideas:
    # * maps created
    # * stats
    # * leaderboard positions
    # * cosmetic collection
    data = request.args
    username = data.get("username")
    if username:
        user = User.query.filter_by(username=username).first()
        if not user:
            return jsonify({"error": "User not found"}), 404
    return jsonify(user.to_json()),200

@account_bp.route("/avatar", methods=["GET"])
def get_avatar():
    # Looking up other users' avatars is public (the tutorial uses it while logged out);
    # asking for your own avatar, with no ?username=, still needs a login.
    usernames = request.args.getlist("username")
    if len(usernames) == 0:
        return _get_own_avatar()
    users = User.query.filter(User.username.in_(usernames))
    return jsonify([user.to_json() for user in users]),200

@login_required()
def _get_own_avatar(user):
    return jsonify(user.to_json()),200

def _get_or_create_coins(user):
    coins = UserCoins.query.filter_by(user_id=user.id).first()
    if not coins:
        # Create new entry with default coins (assumed 0)
        coins = UserCoins(user_id=user.id, coins=0)
        db.session.add(coins)
        db.session.commit()
    return coins

@account_bp.route("/coins", methods=["GET"])
@login_required()
def get_coins(user):
    coins = _get_or_create_coins(user)
    return jsonify({
        "coins": coins.coins,
    }), 200

@account_bp.route("/me", methods=["GET"])
@login_required()
def get_me(user):
    data = user.to_json()
    data["coins"] = _get_or_create_coins(user).coins
    data["is_new"] = user.is_new
    return jsonify(data), 200

@account_bp.route("/new", methods=["GET","POST"])
@login_required()
def get_new(user):
    if request.method == "GET":
        return jsonify({"is_new": user.is_new}), 200
    elif request.method == "POST":
        user.is_new = False
        db.session.commit()
        return jsonify({"is_new": False}), 200
    