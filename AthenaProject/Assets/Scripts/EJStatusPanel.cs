using System;
using UnityEngine;
using UnityEngine.UI;
using WebSocketSharp;
using System.Collections;
using System.Collections.Concurrent;

public class EJStatusPanel : MonoBehaviour
{
    public Camera mainCamera;
    public RawImage displayStatus;
    public EJRecommPanels recommPanels;
    private WebSocket ws;

    // UI Panel Positioning and Following Effect
    Transform jointHead = null;
    float distanceFromHead = 3f; // Distance forward from the head
    float heightOffset = -0.5f; // Height above the head
    float positionLerpRate = 1.5f; // Speed at which the UI position updates
    float rotationSlerpRate = 3f; // Speed at which the UI rotation updates

    private string userId;
    private ConcurrentQueue<string> messageQueue = new ConcurrentQueue<string>();

    internal void Init(ulong userId)
    {
        string userIdString = userId.ToString();
        this.userId = userIdString.Substring(0, 4);
        recommPanels.SetUserId(this.userId);
        Debug.Log($"XXX EJStatusPanel Init userId : {this.userId}");

        ws = new WebSocket(EJConfig.serverURL.Replace("http", "ws") + "/ws/status_panel");
        ws.OnMessage += (sender, e) => { messageQueue.Enqueue(e.Data); };
        ws.OnOpen += (sender, e) =>
        {
            Debug.Log("XXX WebSocket Opened");
            ws.Send(JsonUtility.ToJson(new StatusRequest { UserId = this.userId }));
        };
        ws.OnError += (sender, e) => { Debug.LogError("XXX WebSocket Error: " + e.Message); };
        ws.OnClose += (sender, e) => { Debug.Log("XXX WebSocket Closed"); };
        ws.Connect();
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
            targetPosition.y = 0.3f;
            // Smoothly transition to the target position
            transform.position = Vector3.Lerp(transform.position, targetPosition, Time.deltaTime * positionLerpRate);

            // Determine the direction to look at on the x,z plane, ideally towards the camera
            Vector3 cameraPosition = mainCamera.transform.position;
            cameraPosition.y = transform.position.y; // Ignore the y component for the look direction
            Vector3 lookDirection = (targetPosition - cameraPosition).normalized;
            Quaternion targetRotation = Quaternion.LookRotation(lookDirection, Vector3.up);

            Quaternion tiltedTargetRotation = targetRotation * Quaternion.Euler(50f, 0f, 0f);
            transform.rotation = Quaternion.Slerp(transform.rotation, tiltedTargetRotation, Time.deltaTime * rotationSlerpRate);
        }

        // Process messages if any are in the queue
        while (messageQueue.TryDequeue(out string base64))
        {
            StartCoroutine(UpdateTexture(base64));
        }
    }
    IEnumerator UpdateTexture(string base64)
    {
        byte[] imageBytes = Convert.FromBase64String(base64);
        Texture2D texture = new Texture2D(2, 2);
        if (texture.LoadImage(imageBytes))
        {
            displayStatus.texture = texture;
        }
        else
        {
            Debug.LogError("Error loading texture from base64 data");
        }
        yield break;
    }

    void OnDestroy()
    {
        if (ws != null)
        {
            ws.Close();
        }
    }
}
