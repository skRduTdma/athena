using UnityEngine;
using UnityEngine.UI;
using UnityEngine.Networking;
using System.Collections;
using System;
using System.Text;

public class EJStatusPanel : MonoBehaviour
{
    public Camera mainCamera;
    float distanceFromHead = 1f;
    public Vector3 offsetFromCenter = new Vector3(0.81f, -0.46f, -1.02f);
    public float followSpeed = 5f;
    public RawImage displayImage;
    public Text displaySummary;

    private float statusFetchInterval = 5f; // Interval to fetch the image in seconds
    private float statusFetchRetrialInterval= 5f;
    string imageRequestUrl = EJConfig.serverURL + "/fetch_status";
    private string userId;
    private bool uiFlag = false;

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

    void Update()
    {
        if (!uiFlag)
        {
            // Initial setup for parenting and positioning the StatusCanvas
            Transform playerAvatarRig = transform.parent;
            Transform localAvatar = playerAvatarRig.Find("LocalAvatar");
            Transform jointHead = localAvatar.Find("Joint Head");

            if (jointHead)
            {
                transform.SetParent(jointHead, false); // Set 'worldPositionStays' to false to retain local orientation

                // Set local position and scale
                RectTransform rectTransform = GetComponent<RectTransform>(); // Assuming this script is attached to a Canvas with a RectTransform
                rectTransform.anchoredPosition3D = new Vector3(-0.18f, 2.24f, 0.06f);
                rectTransform.localScale = new Vector3(0.05f, 0.05f, 1f); // Scale might need to be adjusted based on your canvas settings

                // Set local rotation using Euler angles
                rectTransform.localEulerAngles = new Vector3(-78.1f, -78.25f, -12.1f);

                uiFlag = true;
            }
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
                byte[] imageBytes = Convert.FromBase64String(response.ImageData);

                // Load the image
                Texture2D texture = new Texture2D(2, 2);
                bool imageLoadSuccess = texture.LoadImage(imageBytes); // Use the decoded bytes

                if (imageLoadSuccess)
                {
                    displayImage.texture = texture;
                    displaySummary.text = "내용 요약: "+response.SummaryText;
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
