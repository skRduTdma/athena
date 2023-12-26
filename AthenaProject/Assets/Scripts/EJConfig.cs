using System;
using System.Collections.Generic;

public static class EJConfig
{
    public static string serverURL = "http://147.46.219.130:8000";
    public static Dictionary<string, string> questToRift = new Dictionary<string, string>
    {
        {"7029027260462921", "5869914539778225"},
        {"7133568729987433", "6651169064965211"},
        {"6235306766569953", "6986317341420862"}
    };
    public static Dictionary<string, string> riftToQuest = new Dictionary<string, string>
    {
        {"5869914539778225", "7029027260462921"},
        {"6651169064965211", "7133568729987433"},
        {"6986317341420862", "6235306766569953"}
    };
    public static string ConvertUserIdByDeviceType(string localDeviceType, string userId)
    {
        if (localDeviceType == "Quest" && riftToQuest.ContainsKey(userId))
        {
            return riftToQuest[userId];
        }
        else if (localDeviceType == "Rift" && questToRift.ContainsKey(userId))
        {
            return questToRift[userId];
        }

        return userId;
    }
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
