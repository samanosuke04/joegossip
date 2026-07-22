import os

from dotenv import load_dotenv
from flask import Flask, jsonify
from flask_cors import CORS
from flask_socketio import SocketIO, emit, join_room, leave_room
from models import Channel, Message, Station, User, db

load_dotenv()

app = Flask(__name__)
CORS(app)

DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")
DB_HOST = os.getenv("DB_HOST")
DB_NAME = os.getenv("DB_NAME")

app.config["SQLALCHEMY_DATABASE_URI"] = (
    f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}/{DB_NAME}"
)
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db.init_app(app)

socketio = SocketIO(app, cors_allowed_origins="*")


@app.route("/")
def home():
    return jsonify({"message": "JoeGossip backend is running"})


@app.route("/messages/<int:channel_id>")
def get_messages(channel_id):
    messages = (
        Message.query.filter_by(channel_id=channel_id)
        .order_by(Message.created_at.asc())
        .all()
    )

    return jsonify(
        [
            {
                "id": msg.id,
                "content": msg.content,
                "channel_id": msg.channel_id,
                "sender_id": msg.sender_id,
                "sender_name": msg.sender.name,
                "station_id": msg.station_id,
                "station_name": msg.station.station_name,
                "created_at": msg.created_at.strftime("%Y-%m-%d %H:%M:%S"),
            }
            for msg in messages
        ]
    )


@socketio.on("connect")
def handle_connect():
    print("Socket.IO client connected")


@socketio.on("disconnect")
def handle_disconnect():
    print("Socket.IO client disconnected")


@socketio.on("join_channel")
def handle_join_channel(data):
    channel_id = int(data["channel_id"])
    socket_room = f"channel_{channel_id}"

    join_room(socket_room)

    emit(
        "joined_channel",
        {
            "channel_id": channel_id,
            "message": f"Joined channel {channel_id}",
        },
    )


@socketio.on("leave_channel")
def handle_leave_channel(data):
    channel_id = int(data["channel_id"])
    socket_room = f"channel_{channel_id}"

    leave_room(socket_room)


@socketio.on("send_message")
def handle_send_message(data):
    try:
        channel_id = int(data["channel_id"])
        sender_id = int(data["sender_id"])
        station_id = int(data["station_id"])
        content = data["content"].strip()

        if not content:
            emit("message_error", {"message": "Message cannot be empty"})
            return

        channel = db.session.get(Channel, channel_id)
        sender = db.session.get(User, sender_id)
        station = db.session.get(Station, station_id)

        if channel is None:
            emit("message_error", {"message": "Channel not found"})
            return

        if sender is None:
            emit("message_error", {"message": "Sender not found"})
            return

        if station is None:
            emit("message_error", {"message": "Station not found"})
            return

        message = Message(
            content=content,
            channel_id=channel_id,
            sender_id=sender_id,
            station_id=station_id,
        )

        db.session.add(message)
        db.session.commit()

        message_data = {
            "id": message.id,
            "content": message.content,
            "channel_id": message.channel_id,
            "sender_id": message.sender_id,
            "sender_name": sender.name,
            "station_id": message.station_id,
            "station_name": station.station_name,
            "created_at": message.created_at.strftime("%Y-%m-%d %H:%M:%S"),
        }

        emit(
            "new_message",
            message_data,
            to=f"channel_{channel_id}",
        )

    except (KeyError, TypeError, ValueError) as error:
        db.session.rollback()

        emit(
            "message_error",
            {"message": f"Invalid message data: {error}"},
        )

    except Exception as error:
        db.session.rollback()
        print(f"Failed to send message: {error}")

        emit(
            "message_error",
            {"message": "The message could not be sent"},
        )


if __name__ == "__main__":
    socketio.run(app, debug=True, port=5000)
