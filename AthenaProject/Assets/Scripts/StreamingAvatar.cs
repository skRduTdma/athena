using Oculus.Avatar2;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using Photon.Pun;
using System;
using Oculus.Platform;

public class StreamingAvatar : OvrAvatarEntity
{
    private AvatarPlayerController playerController;
    PhotonView view;

    public GameObject mainCamera;
    WaitForSeconds waitTime = new WaitForSeconds(.08f);
    public byte[] avatarBytes;

    protected override void Awake()
    {
        // Getting User ID
        Users.GetLoggedInUser().OnComplete(message =>
        {
            if (!message.IsError)
            {
                _userId = message.Data.ID;
                Debug.Log("XXX User ID " + _userId.ToString());

                // AFter getting ID load the avatar appearance
                StartLoadingAvatar();
                base.Awake();
            }
            else
            {
                var e = message.GetError();
                OvrAvatarLog.LogError($"Error loading CDN avatar: {e.Message}. Falling back to local avatar");
            }
        });
    }

    public void StartLoadingAvatar()
    {
        // Avatar view for streaming
        view = GetComponent<PhotonView>();
        if (view.IsMine)
        {
            SetIsLocal(true);
            _creationInfo.features = Oculus.Avatar2.CAPI.ovrAvatar2EntityFeatures.Preset_Default;
            SetBodyTracking(FindObjectOfType<SampleInputManager>());
            SetLipSync(FindObjectOfType<OvrAvatarLipSyncContext>());
        }
        else
        {
            SetIsLocal(false);
            _creationInfo.features = Oculus.Avatar2.CAPI.ovrAvatar2EntityFeatures.Preset_Remote;
            // May need to care
            mainCamera.SetActive(false);
        }

        StartCoroutine(LoadAvatarWithId());
    }

    IEnumerator LoadAvatarWithId()
    {
        var hasAvatarRequest = OvrAvatarManager.Instance.UserHasAvatarAsync(_userId);
        while (!hasAvatarRequest.IsCompleted) { yield return null; }
        
        LoadUser();
    }

    public void AvatarCreated()
    {
        if (view.IsMine)
        {
            StartCoroutine(StreamAvatarData());
        }
    }

    IEnumerator StreamAvatarData()
    {
        avatarBytes = RecordStreamData(activeStreamLod);
        view.RPC(nameof(RPC_PlayAvatarData), RpcTarget.Others, avatarBytes);
        yield return waitTime;
        StartCoroutine(StreamAvatarData());
    }

    [PunRPC]
    public void RPC_PlayAvatarData(byte[] aBytes)
    {
        avatarBytes = aBytes;
        ApplyStreamData(avatarBytes);
    }
}
