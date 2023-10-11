using Oculus.Avatar2;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;

public class StreamingAvatar : OvrAvatarEntity
{
    private AvatarPlayerController playerController;

    // Start is called before the first frame update
    public void StartAvatar(AvatarPlayerController playerCon)
    {
        playerController = playerCon;
        _userId = playerController._userId;
        StartCoroutine(LoadAvatarWithId());
    }

    IEnumerator LoadAvatarWithId()
    {
        var hasAvatarRequest = OvrAvatarManager.Instance.UserHasAvatarAsync(_userId);
        while (!hasAvatarRequest.IsCompleted) { yield return null; }
        
        LoadUser();
    }
}
