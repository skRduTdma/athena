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
    public float spawnRadius = 4.0f;
    private int maxPlayers = 3;
    private string localDeviceType;
    bool[] spawnPointsAvailable = new bool[3];

    private void Awake()
    {
        PhotonNetwork.AddCallbackTarget(this);
        for (int i = 0; i < maxPlayers; i++)
        {
            spawnPointsAvailable[i] = false; // false means available
        }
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
    }

    // Called when the local player successfully joined the room
    public override void OnJoinedRoom()
    {
        Debug.Log("XXX OnJoinedRoom");
        base.OnJoinedRoom();

        Debug.Log("XXX SpawnPlayer");
        int spawnIndex = DetermineSpawnIndex();
        Debug.Log($"XXX Determined spawn index: {spawnIndex}");

        AllocatePlayerSpawn(PhotonNetwork.LocalPlayer.ActorNumber, spawnIndex);
        PhotonNetwork.LocalPlayer.SetCustomProperties(new ExitGames.Client.Photon.Hashtable { { "spawnIndex", spawnIndex } });

        Vector3 spawnPosition = CalculateSpawnPosition(spawnIndex);
        Quaternion spawnRotation = Quaternion.LookRotation(Vector3.zero - spawnPosition);
        GameObject playerObj = PhotonNetwork.Instantiate(playerPrefab.name, spawnPosition, spawnRotation);

        // Fetch and set the UserId after spawning the player
        Users.GetLoggedInUser().OnComplete(message =>
        {
            if (!message.IsError)
            {
                ulong _userId = message.Data.ID;
                Debug.Log("XXX User ID " + _userId.ToString());
                localDeviceType = EJConfig.riftToQuest.ContainsKey(_userId.ToString()) ? "Rift" : "Quest";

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

    private int DetermineSpawnIndex()
    {
        for (int i = 0; i < spawnPointsAvailable.Length; i++)
        {
            if (!spawnPointsAvailable[i]) // If the spawn point is available
            {
                return i;
            }
        }
        return -1; // No available spawn index found
    }

    private void AllocatePlayerSpawn(int actorNumber, int spawnIndex)
    {
        if (spawnIndex < 0 || spawnIndex >= maxPlayers)
        {
            Debug.LogError("Invalid spawn index. Cannot allocate spawn point.");
            return;
        }

        // Retrieve the current spawn points availability array from the room properties
        int[] spawnPointsTaken = PhotonNetwork.CurrentRoom.CustomProperties["spawnPointsAvailable"] as int[] ?? new int[maxPlayers];

        // Check if the spawn point is already taken
        if (spawnPointsTaken[spawnIndex] != 1)
        {
            spawnPointsTaken[spawnIndex] = 1; // Mark the spawn point as taken
            PhotonNetwork.CurrentRoom.SetCustomProperties(new ExitGames.Client.Photon.Hashtable { { "spawnPointsAvailable", spawnPointsTaken } });
        }
        else
        {
            Debug.LogError($"Spawn index {spawnIndex} is already taken.");
            return;
        }
    }

    Vector3 CalculateSpawnPosition(int spawnIndex)
    {
        float angle = 360.0f / maxPlayers * spawnIndex;
        float radian = angle * Mathf.Deg2Rad; // Convert to radians
        Vector3 center = Vector3.zero; // Assuming the center is at (0,0,0)

        // Calculate spawn position
        float x = center.x + spawnRadius * Mathf.Cos(radian);
        float z = center.z + spawnRadius * Mathf.Sin(radian);
        return new Vector3(x, 0, z); // Assuming y is always 0 for a bird's eye view
    }

    public override void OnPlayerEnteredRoom(Player newPlayer)
    {
        Debug.Log("XXX Player Entered");
        base.OnPlayerEnteredRoom(newPlayer);

        StartCoroutine(SetupAvatarForPlayer(newPlayer));
    }

    public override void OnPlayerLeftRoom(Player otherPlayer)
    {
        base.OnPlayerLeftRoom(otherPlayer);

        object playerSpawnIndex;
        if (otherPlayer.CustomProperties.TryGetValue("spawnIndex", out playerSpawnIndex))
        {
            int index = (int)playerSpawnIndex;
            if (index >= 0 && index < maxPlayers)
            {
                spawnPointsAvailable[index] = false; // Mark the spawn point as available again
                // Update the room properties
                int[] spawnPointsTaken = Array.ConvertAll(spawnPointsAvailable, b => b ? 1 : 0);
                PhotonNetwork.CurrentRoom.SetCustomProperties(new ExitGames.Client.Photon.Hashtable { { "spawnPointsAvailable", spawnPointsTaken } });
            }
        }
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
                userIdStr = EJConfig.ConvertUserIdByDeviceType(localDeviceType, userIdStr);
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
}
