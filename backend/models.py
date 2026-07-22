from datetime import datetime, timedelta, timezone

from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

MYT = timezone(timedelta(hours=8))


def malaysia_now():
    return datetime.now(MYT).replace(tzinfo=None)


class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), nullable=False)

    messages = db.relationship("Message", back_populates="sender")


class Station(db.Model):
    __tablename__ = "stations"

    id = db.Column(db.Integer, primary_key=True)
    station_name = db.Column(db.String(50), nullable=False)

    channel_stations = db.relationship("ChannelStation", back_populates="station")
    messages = db.relationship("Message", back_populates="station")


class Channel(db.Model):
    __tablename__ = "channels"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), nullable=False)
    channel_type = db.Column(
        db.Enum("private", "public"), nullable=False, default="private"
    )

    channel_stations = db.relationship("ChannelStation", back_populates="channel")
    messages = db.relationship("Message", back_populates="channel")


class ChannelStation(db.Model):
    __tablename__ = "channel_stations"

    id = db.Column(db.Integer, primary_key=True)

    channel_id = db.Column(db.Integer, db.ForeignKey("channels.id"), nullable=False)
    station_id = db.Column(db.Integer, db.ForeignKey("stations.id"), nullable=False)

    channel = db.relationship("Channel", back_populates="channel_stations")
    station = db.relationship("Station", back_populates="channel_stations")


class Message(db.Model):
    __tablename__ = "messages"

    id = db.Column(db.Integer, primary_key=True)
    content = db.Column(db.String(500), nullable=False)

    channel_id = db.Column(db.Integer, db.ForeignKey("channels.id"), nullable=False)
    sender_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    station_id = db.Column(db.Integer, db.ForeignKey("stations.id"), nullable=False)

    created_at = db.Column(db.DateTime, nullable=False, default=malaysia_now)

    channel = db.relationship("Channel", back_populates="messages")
    sender = db.relationship("User", back_populates="messages")
    station = db.relationship("Station", back_populates="messages")
