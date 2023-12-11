using UnityEngine;
using UnityEngine.UI;
using UnityEngine.Networking;
using System.Collections;
using System;
using System.Text;

public class EJStatusPanel : MonoBehaviour
{
    public Camera mainCamera;
    public RawImage displayStatus;
    public RawImage displayVariation;
    public Text displaySummary;
    public Text displayRecommendation;

    // UI Panel Positioning and Following Effect
    Transform jointHead = null;
    float distanceFromHead = 3f; // Distance forward from the head
    float heightOffset = -0.5f; // Height above the head
    float positionLerpRate = 1.5f; // Speed at which the UI position updates
    float rotationSlerpRate = 3f; // Speed at which the UI rotation updates

    private float statusFetchInterval = 5f; // Interval to fetch the image in seconds
    private float statusFetchRetrialInterval = 5f;
    string imageRequestUrl = EJConfig.serverURL + "/fetch_status";
    private string userId;


    internal void Init(ulong userId)
    {
        string userIdString = userId.ToString();
        this.userId = userIdString.Substring(0, 4);
        Debug.Log($"XXX EJStatusPanel Init userId : {this.userId}");
    }

    private void Start()
    {
        StartCoroutine(FetchImageAtInterval());

    }

    private void AssignJointHeadTransform()
    {
        Transform playerAvatarRig = transform.parent;
        Transform localAvatar = playerAvatarRig.Find("LocalAvatar");
        jointHead = localAvatar.Find("Joint Head");
    }

    void Update()
    {
        if (!jointHead)
            AssignJointHeadTransform();
        else
        {
            Camera mainCamera = Camera.main;

            // Calculate the target position with offset from the head
            Vector3 targetPosition = jointHead.position + (mainCamera.transform.forward * distanceFromHead) + (Vector3.up * heightOffset);
            // Smoothly transition to the target position
            transform.position = Vector3.Lerp(transform.position, targetPosition, Time.deltaTime * positionLerpRate);

            // Determine the direction to look at, ideally towards the camera
            Vector3 lookDirection = (transform.position - mainCamera.transform.position).normalized;
            // Calculate the target rotation to look at the camera
            Quaternion targetRotation = Quaternion.LookRotation(lookDirection, mainCamera.transform.up);
            // Smoothly transition to the target rotation
            transform.rotation = Quaternion.Slerp(transform.rotation, targetRotation, Time.deltaTime * rotationSlerpRate);
        }
    }


    IEnumerator FetchImageAtInterval()
    {
        while (true)
        {
            if (!string.IsNullOrEmpty(userId))
            {
                yield return GetStatus();
                yield return new WaitForSeconds(statusFetchInterval);
            }
            else
            {
                yield return new WaitForSeconds(statusFetchRetrialInterval);
            }
        }
    }

    IEnumerator GetStatus()
    {
        // Construct JSON data with the user ID
        string jsonData = JsonUtility.ToJson(new StatusRequest { UserId = userId });

        // Create a new UnityWebRequest with the JSON data
        using (UnityWebRequest request = new UnityWebRequest(imageRequestUrl, "POST"))
        {
            byte[] bodyRaw = Encoding.UTF8.GetBytes(jsonData);
            request.uploadHandler = new UploadHandlerRaw(bodyRaw);
            request.downloadHandler = new DownloadHandlerBuffer();
            request.SetRequestHeader("Content-Type", "application/json");

            yield return request.SendWebRequest();

            if (request.result == UnityWebRequest.Result.Success)
            {
                // Deserialize the JSON response
                var response = JsonUtility.FromJson<StatusResponse>(request.downloadHandler.text);

                // Decode the base64 image data
                byte[] statusBytes = Convert.FromBase64String(response.StatusImage);
                byte[] variationBytes = Convert.FromBase64String(response.VariationImage);

                // Load the image
                Texture2D statusTexture = new Texture2D(2, 2);
                bool statusSuccess = statusTexture.LoadImage(statusBytes); // Use the decoded bytes
                Texture2D variationTexture = new Texture2D(2, 2);
                bool variationSuccess = variationTexture.LoadImage(variationBytes);

                if (statusSuccess && variationSuccess)
                {
                    displayStatus.texture = statusTexture;
                    displayVariation.texture = variationTexture;
                    displaySummary.text = "내용 요약: "+response.SummaryText;
                    displayRecommendation.text = "추천 내용: " + response.RecommendText;
                }
                else
                {
                    Debug.LogError("Error loading image into texture.");
                }
            }
            else
            {
                Debug.LogError(request.error);
            }
        }
    }
}
