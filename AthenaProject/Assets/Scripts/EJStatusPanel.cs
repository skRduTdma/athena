using UnityEngine;
using UnityEngine.UI;
using UnityEngine.Networking;
using System.Collections;
using System;
using System.Text;

public class EJStatusPanel : MonoBehaviour
{
    public Camera mainCamera;
    public float distanceFromCamera = 1.0f;
    public Vector3 offsetFromCenter;
    public float followSpeed = 5f;
    public RawImage displayImage;

    private float statusFetchInterval = 10f; // Interval to fetch the image in seconds
    private float statusFetchRetrialInterval= 5f;
    string imageRequestUrl = EJConfig.serverURL + "/fetch_status_image";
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

    void Update()
    {
        Vector3 targetPosition = mainCamera.transform.position + mainCamera.transform.forward * distanceFromCamera + offsetFromCenter;
        Quaternion targetRotation = Quaternion.LookRotation(targetPosition - mainCamera.transform.position);

        // Smoothly interpolate to the target position
        this.transform.position = Vector3.Lerp(this.transform.position, targetPosition, followSpeed * Time.deltaTime);

        // Smoothly interpolate to the target rotation
        this.transform.rotation = Quaternion.Slerp(this.transform.rotation, targetRotation, followSpeed * Time.deltaTime);
    }

    IEnumerator FetchImageAtInterval()
    {
        while (true)
        {
            if (!string.IsNullOrEmpty(userId))
            {
                yield return GetImage();
                yield return new WaitForSeconds(statusFetchInterval);
            }
            else
            {
                yield return new WaitForSeconds(statusFetchRetrialInterval);
            }
        }
    }

    IEnumerator GetImage()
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
                // The response should be the image data
                Texture2D texture = new Texture2D(2, 2); // Create a new Texture2D (the size will be replaced)
                bool imageLoadSuccess = texture.LoadImage(request.downloadHandler.data); // Load image data into the texture

                if (imageLoadSuccess)
                {
                    displayImage.texture = texture; // Set the texture to the display image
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
