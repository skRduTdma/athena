using UnityEngine;
using Photon.Voice;
using System;
using System.Net.Http;
using System.Threading.Tasks;
using System.Collections.Generic;
using Photon.Voice.Unity;
using System.Text;

[RequireComponent(typeof(Recorder))]
[DisallowMultipleComponent]
public class EJTransmitOutgoingAudio : VoiceComponent
{
    private const int ChunkSize = 800; // The size of audio data chunks to send
    private List<float> currentChunk = new List<float>(ChunkSize);
    private HttpClient client = new HttpClient();
    private string userId;

    public void Init(ulong userId)
    {
        string userIdString = userId.ToString();
        this.userId = userIdString.Substring(0, 4);
        Debug.Log($"XXX EJTransmitOutgoingAudio Init userId : {this.userId}");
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
            Debug.Log("XXX Sending audio chunk."); // Debugging line
            Task.Run(() => SendAudioChunkToServer(chunkToSend, this.userId));

            // Clear the current chunk so we can start filling it up again
            currentChunk.Clear();
        }
    }

    // Method to send an audio data chunk and userId to the server
    private async Task SendAudioChunkToServer(float[] chunk, string userId)
    {
        try
        {
            byte[] chunkBytes = FloatArrayToByteArray(chunk);
            long timestamp = DateTimeOffset.UtcNow.ToUnixTimeMilliseconds(); // Get current UTC timestamp in milliseconds

            AudioData data = new AudioData
            {
                UserId = userId,
                AudioChunk = Convert.ToBase64String(chunkBytes),
                Timestamp = timestamp
            };
            string jsonContent = JsonUtility.ToJson(data);
            StringContent stringContent = new StringContent(jsonContent, Encoding.UTF8, "application/json");

            HttpResponseMessage response = await client.PostAsync(EJConfig.serverURL + "/upload_audio", stringContent);
            response.EnsureSuccessStatusCode();

            string responseBody = await response.Content.ReadAsStringAsync();
            Debug.Log($"XXX Audio chunk and userId successfully sent to server. Response: {responseBody}");
        }
        catch (Exception e)
        {
            Debug.LogError($"XXX Error sending audio chunk, userId, and timestamp: {e.Message}");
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
}
