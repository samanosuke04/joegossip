import { useEffect, useState } from "react";
import { socket } from "./socket";

function App() {
  const [messages, setMessages] = useState([]);
  const [content, setContent] = useState("");

  const channelId = 1;
  const currentUserId = 1;
  const currentStationId = 1;

  function sendMessage() {
    const trimmedContent = content.trim();

    if (!trimmedContent) return;

    socket.emit("send_message", {
      content: trimmedContent,
      channel_id: channelId,
      sender_id: currentUserId,
      station_id: currentStationId,
    });

    setContent("");
  }

  useEffect(() => {
    socket.connect();

    socket.emit("join_channel", {
      channel_id: channelId,
    });

    socket.on("new_message", (message) => {
      setMessages((currentMessages) => [...currentMessages, message]);
    });

    socket.on("message_error", (error) => {
      console.error(error.message);
    });

    return () => {
      socket.emit("leave_channel", {
        channel_id: channelId,
      });

      socket.off("new_message");
      socket.off("message_error");
      socket.disconnect();
    };
  }, []);

  return (
    //CONTAINER
    <div className="bg-zinc-300 min-h-screen min-w-screen flex items-center justify-center">
      {/* APP */}
      <div className="bg-zinc-100 w-sm h-128 border-zinc-500 border rounded-md flex flex-col gap-4 p-4">
        <h1 className="text-xl font-semibold">JoeGossip</h1>
        {/* ROOM CONTAINER */}
        <div className="overflow-y-auto h-24 w-full bg-zinc-100 border border-zinc-300 rounded-box">
          <table className="table table-xs table-pin-rows w-full">
            <thead>
              <tr className="text-base-content font-normal bg-zinc-300">
                <th className="w-2/3">Rooms</th>
                <th className="w-1/3">Status</th>
              </tr>
            </thead>
            <tbody>
              <tr>
                <td>Lounge</td>
                <td>Online</td>
              </tr>
              <tr>
                <td>Room 1</td>
                <td>Online</td>
              </tr>
              <tr>
                <td>Room 2</td>
                <td>Online</td>
              </tr>
              <tr>
                <td>Room 3</td>
                <td>Online</td>
              </tr>
            </tbody>
          </table>
        </div>
        {/* CHATBOX */}
        <div className="flex flex-col flex-1 overflow-y-auto border border-zinc-300 bg-zinc-200 rounded-md px-2">
          <div className="chat chat-start">
            <div className="chat-image avatar">
              <div className="w-10 rounded-full bg-neutral text-white flex items-center justify-center">
                <span className="font-bold">R1</span>
              </div>
            </div>
            <div className="chat-header">
              Room 1<time className="text-xs opacity-50">12:45</time>
            </div>
            <div className="chat-bubble text-xs">
              Yes anything dr? sorry was busy dispensing
            </div>
          </div>
          {messages.map((message) => (
            <div key={message.id} className="chat chat-start">
              <div className="chat-header">
                {message.sender_name} from {message.station_name}
                <time className="ml-2 text-xs opacity-50">
                  {message.created_at}
                </time>
              </div>

              <div className="chat-bubble text-xs">{message.content}</div>
            </div>
          ))}
        </div>
        {/* MESSAGE BOX */}
        <div className="flex gap-4">
          <input
            className="input input-sm"
            value={content}
            onChange={(event) => setContent(event.target.value)}
            onKeyDown={(event) => {
              if (event.key === "Enter") {
                sendMessage();
              }
            }}
          />
          <button className="btn btn-sm btn-primary" onClick={sendMessage}>
            Send
          </button>
          <button className="btn btn-sm btn-secondary">Talk</button>
        </div>
      </div>
    </div>
  );
}

export default App;
