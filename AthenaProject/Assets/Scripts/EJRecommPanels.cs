using UnityEngine;
using UnityEngine.UI;
using WebSocketSharp;
using System.Collections.Concurrent;

public class EJRecommPanels : MonoBehaviour
{
    public Camera mainCamera;
    public GameObject[] optionPanels = new GameObject[3];
    public Text[] recommTexts = new Text[3];
    private string userId;
    private WebSocket ws;
    private ConcurrentQueue<string> messageQueue = new ConcurrentQueue<string>();

    internal void SetUserId(string userId)
    {
        this.userId = userId;
        ws = new WebSocket(EJConfig.serverURL.Replace("http", "ws") + "/ws/recommendation");
        ws.OnMessage += (sender, e) => { messageQueue.Enqueue(e.Data); };
        ws.OnOpen += (sender, e) =>
        {
            Debug.Log("WebSocket Opened");
            ws.Send(JsonUtility.ToJson(new StatusRequest { UserId = this.userId }));
        };
        ws.OnError += (sender, e) => { Debug.LogError("WebSocket Error: " + e.Message); };
        ws.OnClose += (sender, e) => { Debug.Log("WebSocket Closed"); };
        ws.Connect();
    }

    private void Update()
    {
        while (messageQueue.TryDequeue(out string message))
        {
            var recommendationResponse = JsonUtility.FromJson<RecommendationResponse>(message);
            UpdateOptionPanelsWithRecommendations(recommendationResponse);
        }
    }

    private void UpdateOptionPanelsWithRecommendations(RecommendationResponse recommendations)
    {
        for (int i = 0; i < recommTexts.Length; i++)
        {
            recommTexts[i].text = recommendations.GetOption(i);
        }
    }

    private void OnDestroy()
    {
        if (ws != null)
        {
            ws.Close();
        }
    }
}