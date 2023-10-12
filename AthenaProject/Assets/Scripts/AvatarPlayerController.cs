using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using Oculus.Platform;
using Oculus.Avatar2;
using System;
using Photon.Pun;
using Photon.Realtime;

public class AvatarPlayerController : MonoBehaviourPunCallbacks
{
    public string appId;
    public string sampleAvatar = "sampleAvatar";

    public GameObject playerGo;
    public GameObject playerPrefab;
    public Transform startRigTransform;
    public int playerNum;
    public Transform[] playerSpawnPoints = new Transform[3];
    public bool serverBool;

    private void Awake()
    {
        try
        {
            Core.AsyncInitialize();
            Entitlements.IsUserEntitledToApplication().OnComplete(EntitlementCallback);
        }
        catch (UnityException e)
        {
            Debug.LogError("Platform failed to initialize due to exception.");
            Debug.LogException(e);
            // Immediately quit the application.
            UnityEngine.Application.Quit();
        }
    }

    // Called when the Meta Quest Platform completes the async entitlement check request and a result is available.
    void EntitlementCallback(Message msg)
    {
        if (msg.IsError) // User failed entitlement check
        {
            UnityEngine.Application.Quit();
        }
        else // User passed entitlement check
        {
            // Log the succeeded entitlement check for debugging.
            Debug.Log("XXX App On!");
            StartCoroutine(StartOVRPlatform());
        }
    }

    IEnumerator StartOVRPlatform()
    {
        if (OvrPlatformInit.status == OvrPlatformInitStatus.NotStarted)
        {
            OvrPlatformInit.InitializeOvrPlatform();
        }

        while (OvrPlatformInit.status != OvrPlatformInitStatus.Succeeded)
        {
            if (OvrPlatformInit.status == OvrPlatformInitStatus.Failed)
            {
                OvrAvatarLog.LogError($"Error initializing OvrPlatform. Falling back to local avatar", sampleAvatar);
                //LoadLocalAvatar();
                yield break;
            }

            yield return null;
        }
        
        ConnectToServer();
    }

    public void ConnectToServer()
    {
        Debug.Log("XXX ConnectToServer");
        PhotonNetwork.SendRate = 30;
        PhotonNetwork.SerializationRate = 20;
        PhotonNetwork.AutomaticallySyncScene = true;

        PhotonNetwork.ConnectUsingSettings();
    }

    public override void OnConnectedToMaster()
    {
        Debug.Log("XXX OnConnectedToMaster");
        base.OnConnectedToMaster();
        Photon.Realtime.RoomOptions roomOptions = new Photon.Realtime.RoomOptions
        {
            MaxPlayers = 3,
            IsVisible = true,
            IsOpen = true,
        };

        PhotonNetwork.JoinOrCreateRoom("GameRoom", roomOptions, TypedLobby.Default);
    }

    public override void OnCreatedRoom()
    {
        Debug.Log("XXX OnCreatedRoom");
        base.OnCreatedRoom();
        serverBool = true;
    }

    public override void OnJoinedRoom()
    {
        Debug.Log("XXX OnJoinedRoom");
        base.OnJoinedRoom();
        //PhotonNetwork.CurrentRoom.PlayerCount
        playerNum = PhotonNetwork.CurrentRoom.PlayerCount - 1;
        
        if (playerNum <= playerSpawnPoints.Length)
        {
            startRigTransform = playerSpawnPoints[playerNum].transform;
        }
        else
        {
            startRigTransform = playerSpawnPoints[0].transform;
        }

        SpawnPlayer();
    }

    private void SpawnPlayer()
    {
        Debug.Log("XXX SpawnPlayer");
        playerGo = PhotonNetwork.Instantiate(playerPrefab.name, startRigTransform.position, startRigTransform.rotation);
        startRigTransform.gameObject.SetActive(false);
    }
}
