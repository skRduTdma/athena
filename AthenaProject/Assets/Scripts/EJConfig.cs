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
    public string VariationImage;
    public string SummaryText;
    public string RecommendText;
}