using System;

public static class EJConfig
{
    public static string serverURL = "http://147.46.219.130:8000";
}

[Serializable]
public class AudioData
{
    public string UserId;
    public string AudioChunk;
    public long Timestamp; // Unix timestamp in milliseconds
}

[Serializable]
public class StatusRequest
{
    public string UserId;
}

[Serializable]
public class StatusResponse
{
    public string StatusImage;
}

[Serializable]
public class RecommendationResponse
{
    public string option0;
    public string option1;
    public string option2;

    public string GetOption(int index)
    {
        switch (index)
        {
            case 0: return option0;
            case 1: return option1;
            case 2: return option2;
            default: return "";
        }
    }
}
