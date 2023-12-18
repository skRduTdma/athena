using UnityEngine;
using System.Collections;
using UnityEngine.UI;
using UnityEngine.Networking;
using System;
using System.Text;

public class EJRecommPanels : MonoBehaviour
{
    public Camera mainCamera;
    public GameObject[] optionPanels = new GameObject[3];
    public Text[] recommTexts = new Text[3];
    private string recommendationFetchUrl = EJConfig.serverURL + "/fetch_recommendation";
    private float recommendationFetchInterval = 5f;
    private string userId;

    internal void SetUserId(string userId)
    {
        this.userId = userId;
    }

    private void Start()
    {
        StartCoroutine(FetchRecommendationsAtInterval());
    }

    IEnumerator FetchRecommendationsAtInterval()
    {
        while (true)
        {
            yield return GetRecommendations();
            yield return new WaitForSeconds(recommendationFetchInterval);
        }
    }

    IEnumerator GetRecommendations()
    {
        string jsonData = JsonUtility.ToJson(new StatusRequest { UserId = userId });

        // The API should return a JSON object with keys "0", "1", and "2" representing each option
        using (UnityWebRequest request = new UnityWebRequest(recommendationFetchUrl, "POST"))
        {
            byte[] bodyRaw = Encoding.UTF8.GetBytes(jsonData);
            request.uploadHandler = new UploadHandlerRaw(bodyRaw);
            request.downloadHandler = new DownloadHandlerBuffer();
            request.SetRequestHeader("Content-Type", "application/json");

            yield return request.SendWebRequest();
            if (request.result == UnityWebRequest.Result.Success)
            {
                var recommendationResponse = JsonUtility.FromJson<RecommendationResponse>(request.downloadHandler.text);
                UpdateOptionPanelsWithRecommendations(recommendationResponse);
            }
            else
            {
                Debug.LogError(request.error);
            }
        }
    }

    private void UpdateOptionPanelsWithRecommendations(RecommendationResponse recommendations)
    {
        for (int i = 0; i < recommTexts.Length; i++)
        {
            recommTexts[i].text = recommendations.GetOption(i);
        }
    }
}