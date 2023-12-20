using UnityEngine;
using Photon.Voice;
using System;
using System.Threading.Tasks;
using System.Collections.Generic;
using Photon.Voice.Unity;
using System.Text;
using WebSocketSharp;

[RequireComponent(typeof(Recorder))]
[DisallowMultipleComponent]
public class EJTransmitOutgoingAudio : VoiceComponent
{
    private const int ChunkSize = 800; // The size of audio data chunks to send
    private List<float> currentChunk = new List<float>(ChunkSize);
    private WebSocket ws;
    private string userId;

    public void Init(ulong userId)
    {
        string userIdString = userId.ToString();
        this.userId = userIdString.Substring(0, 4);
        Debug.Log($"XXX EJTransmitOutgoingAudio Init userId : {this.userId}");

        // Initialize WebSocket
        ws = new WebSocket(EJConfig.serverURL.Replace("http", "ws") + "/ws/audio_stream");
        ws.OnOpen += (sender, e) => Debug.Log("WebSocket Opened");
        ws.OnError += (sender, e) => Debug.LogError("WebSocket Error: " + e.Message);
        ws.OnClose += (sender, e) => Debug.Log("WebSocket Closed");

        ws.Connect();
    }

    // Called when a PhotonVoice is created and ready
    private void PhotonVoiceCreated(PhotonVoiceCreatedParams photonVoiceCreatedParams)
    {
        VoiceInfo voiceInfo = photonVoiceCreatedParams.Voice.Info;
        Debug.Log($"XXX Photon Voice Initialized: {voiceInfo}");

        if (photonVoiceCreatedParams.Voice is LocalVoiceAudioFloat localVoiceAudioFloat)
        {
            localVoiceAudioFloat.AddPostProcessor(new OutgoingAudioSender(this));
        }
        else
        {
            Debug.LogError("XXX Unsupported audio stream type.");
        }
    }

    // Method to enqueue audio data for processing
    internal void EnqueueAudioData(float[] buf)
    {
        Debug.Log($"XXX Enqueuing audio data: {buf.Length} samples."); // Debugging line
        currentChunk.AddRange(buf);
        if (currentChunk.Count >= ChunkSize)
        {
            // Make a copy of the current chunk to send
            float[] chunkToSend = currentChunk.ToArray();

            // Send chunk to server when we have enough data
            if (ws.ReadyState == WebSocketState.Open)
            {
                Debug.Log("XXX Sending audio chunk."); // Debugging line
                Task.Run(() => SendAudioChunkToWebSocket(chunkToSend, this.userId));
            }
            else
            {
                Debug.LogError("XXX Attempt to send data when WebSocket is not open. State: " + ws.ReadyState);
            }
            
            // Clear the current chunk so we can start filling it up again
            currentChunk.Clear();
        }
    }

    private void SendAudioChunkToWebSocket(float[] chunk, string userId)
    {
        try
        {
            byte[] chunkBytes = FloatArrayToByteArray(chunk);
            long timestamp = DateTimeOffset.UtcNow.ToUnixTimeMilliseconds();

            AudioData data = new AudioData
            {
                UserId = userId,
                AudioChunk = Convert.ToBase64String(chunkBytes),
                Timestamp = timestamp
            };
            string jsonContent = JsonUtility.ToJson(data);

            ws.Send(jsonContent);
        }
        catch (Exception e)
        {
            Debug.LogError("WebSocket Error Sending Data: " + e.Message);
        }
    }

    // Convert float array to byte array
    private byte[] FloatArrayToByteArray(float[] floatArray)
    {
        byte[] byteArray = new byte[floatArray.Length * 4];
        Buffer.BlockCopy(floatArray, 0, byteArray, 0, byteArray.Length);
        return byteArray;
    }

    // Post processor for outgoing audio, forwarding the data to the main component
    class OutgoingAudioSender : IProcessor<float>
    {
        private EJTransmitOutgoingAudio parent;

        public OutgoingAudioSender(EJTransmitOutgoingAudio parent)
        {
            this.parent = parent;
        }

        public float[] Process(float[] buf)
        {
            parent.EnqueueAudioData(buf);
            return buf;
        }

        public void Dispose() { }
    }

    void OnDestroy()
    {
        if (ws != null)
        {
            ws.Close();
        }
    }
}
