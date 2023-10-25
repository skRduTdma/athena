using System.Collections;
using UnityEngine;
using Oculus.Platform;
using Oculus.Avatar2;
using Photon.Pun;
using Photon.Realtime;
using System;
using System.Collections.Generic;

public class EJChatRoomManager : MonoBehaviourPunCallbacks
{
    public string sampleAvatar = "sampleAvatar";

    public GameObject playerPrefab;
    public Transform startRigTransform;
    public int playerNum;
    public Transform[] playerSpawnPoints = new Transform[3];
    public bool serverBool;
    private string localDeviceType;

    private Dictionary<string, string> questToRift = new Dictionary<string, string>
    {
        {"7029027260462921", "5869914539778225"},
        {"7133568729987433", "6651169064965211"},
        {"6235306766569953", "6986317341420862"}
    };

    private Dictionary<string, string> riftToQuest = new Dictionary<string, string>
    {
        {"5869914539778225", "7029027260462921"},
        {"6651169064965211", "7133568729987433"},
        {"6986317341420862", "6235306766569953"}
    };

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

    // Called when the local player successfully joined the room
    public override void OnJoinedRoom()
    {
        Debug.Log("XXX OnJoinedRoom");
        base.OnJoinedRoom();

        // Using PlayerCount as suggested
        playerNum = PhotonNetwork.CurrentRoom.PlayerCount - 1;
        Transform targetTransform = playerNum < playerSpawnPoints.Length ?
            playerSpawnPoints[playerNum].transform :
            playerSpawnPoints[0].transform;

        Debug.Log("XXX SpawnPlayer");
        GameObject playerObj = PhotonNetwork.Instantiate(playerPrefab.name, targetTransform.position, targetTransform.rotation);
        startRigTransform.gameObject.SetActive(false);

        // Fetch and set the UserId after spawning the player
        Users.GetLoggedInUser().OnComplete(message =>
        {
            if (!message.IsError)
            {
                ulong _userId = message.Data.ID;
                Debug.Log("XXX User ID " + _userId.ToString());
                localDeviceType = riftToQuest.ContainsKey(_userId.ToString()) ? "Rift" : "Quest";

                // Set the User ID with a unique key based on player number
                ExitGames.Client.Photon.Hashtable props = new ExitGames.Client.Photon.Hashtable
                {
                    { "UserId", _userId.ToString() }
                };
                PhotonNetwork.LocalPlayer.SetCustomProperties(props);

                // Update PlayerPrefab's _userId after instantiation
                playerObj.GetComponentInChildren<EJAvatarManager>().InitiateAfterFetchingUserId(_userId);
            }
            else
            {
                var e = message.GetError();
                OvrAvatarLog.LogError($"Error loading CDN avatar: {e.Message}. Falling back to local avatar");
            }
        });

        // Setup for players who were already in the room
        foreach (var player in PhotonNetwork.CurrentRoom.Players.Values)
        {
            if (player != PhotonNetwork.LocalPlayer)
            {
                StartCoroutine(SetupAvatarForPlayer(player));
            }
        }
    }

    public override void OnPlayerEnteredRoom(Player newPlayer)
    {
        Debug.Log("XXX Player Entered");
        base.OnPlayerEnteredRoom(newPlayer);

        // Setup for the new player
        StartCoroutine(SetupAvatarForPlayer(newPlayer));
    }

    private IEnumerator SetupAvatarForPlayer(Player player)
    {
        GameObject playerObj = null;
        float timeout = 10.0f;  // wait for 10 seconds
        float interval = 0.5f;  // check every half-second

        while (playerObj == null && timeout > 0)
        {
            playerObj = FindPlayerObjectByOwner(player);
            if (playerObj == null)
            {
                yield return new WaitForSeconds(interval);
                timeout -= interval;
            }
        }

        if (playerObj != null)
        {
            // Check if the User ID exists in the player's properties
            if (player.CustomProperties.ContainsKey("UserId"))
            {
                string userIdStr = player.CustomProperties["UserId"] as string;
                userIdStr = ConvertUserIdByDeviceType(userIdStr);
                if (ulong.TryParse(userIdStr, out ulong userId))
                {
                    Debug.Log("XXX New Player's User ID: " + userId);

                    EJAvatarManager avatarManager = playerObj.GetComponentInChildren<EJAvatarManager>();
                    if (avatarManager != null)
                    {
                        avatarManager.InitiateAfterFetchingUserId(userId);
                    }
                    else
                    {
                        Debug.Log("XXX SetupAvatarForPlayer Failed :: EJAvatarManager component not found on player object");
                    }
                }
                else
                {
                    Debug.LogError("Failed to parse UserId from custom properties.");
                }
            }
            else
            {
                Debug.Log("XXX SetupAvatarForPlayer Failed :: Player does not have User ID");
            }
        }
        else
        {
            Debug.Log("XXX SetupAvatarForPlayer Failed :: Player object not found after waiting");
        }
    }

    private GameObject FindPlayerObjectByOwner(Player owner)
    {
        Debug.Log($"XXX FindPlayerObjectByOwner Player :: {owner}");
        foreach (GameObject obj in GameObject.FindGameObjectsWithTag("PlayerLocalAvatar"))
        {
            PhotonView pv = obj.GetComponent<PhotonView>();
            Debug.Log($"XXX FindPlayerObjectByOwner pv :: {pv.Owner}");
            if (pv != null && pv.Owner == owner)
            {
                return obj;
            }
        }
        return null; // Not found
    }

    public string ConvertUserIdByDeviceType(string userId)
    {
        Debug.Log("XXX localDeviceType: " + localDeviceType);
        if (localDeviceType == "Quest" && riftToQuest.ContainsKey(userId))
        {
            Debug.Log("XXX riftToQuest: " + riftToQuest[userId]);
            return riftToQuest[userId];
        }
        else if (localDeviceType == "Rift" && questToRift.ContainsKey(userId))
        {
            Debug.Log("XXX questToRift: " + questToRift[userId]);
            return questToRift[userId];
        }

        return userId;
    }
}
