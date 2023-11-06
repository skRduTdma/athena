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