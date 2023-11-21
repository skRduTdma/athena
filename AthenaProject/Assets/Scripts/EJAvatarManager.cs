using Oculus.Avatar2;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using Photon.Pun;
using System;
using Oculus.Platform;
using Photon.Voice.PUN;
using Photon.Voice.Unity;

public class EJAvatarManager : OvrAvatarEntity
{
    private PhotonView view;
    public GameObject mainCamera;
    private WaitForSeconds waitTime = new WaitForSeconds(.08f);
    public byte[] avatarBytes;
    public EJStatusPanel statusPanel;
    /* Followings are from OvrAvatarEntity; Do not define again */
    // ulong _userId;
    // protected CAPI.ovrAvatar2EntityViewFlags _activeView;

    protected override void Awake()
    {
        view = GetComponent<PhotonView>();
        Debug.Log($"XXX Awake yet not initiating");
    }
    
    internal void InitiateAfterFetchingUserId(ulong userId)
    {
        _userId = userId;
        Debug.Log($"XXX InitiateAfterFetchingUserId");
        StartLoadingAvatar(view.IsMine);
        base.Awake();
    }

    public void StartLoadingAvatar(bool isLocal)
    {
        Debug.Log($"XXX StartLoadingAvatar IsLocal: {isLocal}");

        // Set features based on whether the avatar is local or remote
        if (isLocal)
        {
            _creationInfo.features = Oculus.Avatar2.CAPI.ovrAvatar2EntityFeatures.Preset_Default;
            SetIsLocal(true);
            SetBodyTracking(FindObjectOfType<SampleInputManager>());
            SetLipSync(FindObjectOfType<OvrAvatarLipSyncContext>());

            // Add Photon Voice components
            var photonVoiceView = gameObject.AddComponent<PhotonVoiceView>();
            var recorder = gameObject.AddComponent<Recorder>();
            var speaker = gameObject.AddComponent<Speaker>();
            var transmission = gameObject.AddComponent<EJTransmitOutgoingAudio>();
            transmission.Init(_userId);
            statusPanel.Init(_userId);

            recorder.TransmitEnabled = true;
            recorder.SamplingRate = POpusCodec.Enums.SamplingRate.Sampling48000;
        }
        else
        {
            _creationInfo.features = Oculus.Avatar2.CAPI.ovrAvatar2EntityFeatures.Preset_Remote;
            _activeView = Oculus.Avatar2.CAPI.ovrAvatar2EntityViewFlags.ThirdPerson;
            SetIsLocal(false);
            mainCamera.SetActive(false);
            statusPanel.gameObject.SetActive(false);
            gameObject.AddComponent<PhotonVoiceView>();
            gameObject.AddComponent<Speaker>();
        }

        StartCoroutine(LoadAvatarWithId());
    }

    IEnumerator LoadAvatarWithId()
    {
        Debug.Log($"XXX LoadAvatarWithId _userId: {_userId}");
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
