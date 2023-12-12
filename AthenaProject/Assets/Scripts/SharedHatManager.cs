using UnityEngine;
using UnityEngine.Networking;
using Photon.Pun;
using System.Collections;
using OVRSimpleJSON;

public class SharedHatManager : MonoBehaviourPunCallbacks
{
    private GameObject hatObject;
    private string backendURL = EJConfig.serverURL + "/get_game_status";
    private float pollingInterval = 1.0f;
    public string status;

    private void Start()
    {
        hatObject = this.gameObject;
        StartCoroutine(PollForColorUpdate());
    }

    IEnumerator PollForColorUpdate()
    {
        while (true)
        {
            yield return new WaitForSeconds(pollingInterval);
            StartCoroutine(GetColorFromBackend());
        }
    }

    IEnumerator GetColorFromBackend()
    {
        UnityWebRequest request = UnityWebRequest.Get(backendURL);
        yield return request.SendWebRequest();

        if (request.isNetworkError || request.isHttpError)
        {
            Debug.LogError("Error fetching color: " + request.error);
        }
        else
        {
            // Parse the JSON response
            JSONNode jsonResponse = JSON.Parse(request.downloadHandler.text);
            string currentHatColor = jsonResponse["current_hat"];
            status = currentHatColor;
            UpdateHatColor(currentHatColor);
        }
    }

    public void UpdateHatColor(string colorStr)
    {
        // Map the color names to Unity colors
        Color newColor = Color.black; // Default color
        switch (colorStr.ToLower())
        {
            case "red":
                newColor = Color.red;
                break;
            case "white":
                newColor = Color.white;
                break;
            case "green":
                newColor = Color.green;
                break;
            case "yellow":
                newColor = Color.yellow;
                break;
            case "black":
                newColor = Color.black;
                break;
            case "blue":
                newColor = Color.blue;
                break;
                // Add more cases if there are more colors
        }

        hatObject.GetComponent<Renderer>().material.color = newColor;
    }

    // Example of an RPC to update color
    [PunRPC]
    public void UpdateHatColorRPC(string colorStr)
    {
        UpdateHatColor(colorStr);
    }

    // Call this method to trigger the RPC
    public void ChangeHatColor(string newColorStr)
    {
        // Ensure this is only called by the owner of the object
        if (photonView.IsMine)
        {
            photonView.RPC("UpdateHatColorRPC", RpcTarget.All, newColorStr);
        }
    }
}
