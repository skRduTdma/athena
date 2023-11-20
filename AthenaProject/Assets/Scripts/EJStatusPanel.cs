using UnityEngine;
using UnityEngine.UI;
using UnityEngine.Networking;
using System.Collections;

public class EJStatusPanel : MonoBehaviour
{
    public Camera mainCamera;
    public float distanceFromCamera = 1.0f;
    public Vector3 offsetFromCenter;
    public float followSpeed = 5f;
    public RawImage displayImage;

    private float imageFetchInterval = 10f; // Interval to fetch the image in seconds
    string imageUrl = EJConfig.serverURL + "/fetch_status_image";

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
            yield return GetImage();
            yield return new WaitForSeconds(imageFetchInterval);
        }
    }

    IEnumerator GetImage()
    {
        UnityWebRequest request = UnityWebRequestTexture.GetTexture(imageUrl);
        yield return request.SendWebRequest();

        if (request.result == UnityWebRequest.Result.Success)
        {
            Texture2D texture = ((DownloadHandlerTexture)request.downloadHandler).texture;
            displayImage.texture = texture;
        }
        else
        {
            Debug.LogError(request.error);
        }
    }
}
