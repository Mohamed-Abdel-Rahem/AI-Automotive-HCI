using System;
using System.Collections.Concurrent;
using System.IO;
using System.Net;
using System.Net.Sockets;
using System.Text;
using System.Threading;
using UnityEngine;

[Serializable]
public class PythonCommand
{
    public string source;
    public string command;
    public float timestamp;
    public CommandPayload payload;
}

[Serializable]
public class CommandPayload
{
    public string shape;
    public float confidence;
    public string direction;
    public int marker_id;
    public string scene;
    public string page;
    public string user_id;
    public string emotion;
    public string level;
}

public class UnityCommandServer : MonoBehaviour
{
    public int port = 9000;
    public GestureActionRouter actionRouter;

    private TcpListener listener;
    private Thread serverThread;
    private readonly ConcurrentQueue<PythonCommand> queue = new ConcurrentQueue<PythonCommand>();
    private volatile bool running;

    void Start()
    {
        running = true;
        serverThread = new Thread(ServerLoop) { IsBackground = true };
        serverThread.Start();
    }

    void Update()
    {
        while (queue.TryDequeue(out var command))
        {
            if (actionRouter != null)
            {
                actionRouter.Handle(command);
            }
        }
    }

    private void ServerLoop()
    {
        listener = new TcpListener(IPAddress.Any, port);
        listener.Start();
        while (running)
        {
            using (var client = listener.AcceptTcpClient())
            using (var stream = client.GetStream())
            using (var reader = new StreamReader(stream, Encoding.UTF8))
            using (var writer = new StreamWriter(stream, Encoding.UTF8) { AutoFlush = true })
            {
                writer.WriteLine("{\"command\":\"SET_TRACKING_MODE\",\"payload\":{\"mode\":\"skeleton\"}}");
                while (running && client.Connected)
                {
                    var line = reader.ReadLine();
                    if (string.IsNullOrWhiteSpace(line)) continue;
                    try
                    {
                        var command = JsonUtility.FromJson<PythonCommand>(line);
                        queue.Enqueue(command);
                    }
                    catch (Exception ex)
                    {
                        Debug.LogWarning("Invalid Python command: " + ex.Message);
                    }
                }
            }
        }
    }

    void OnDestroy()
    {
        running = false;
        listener?.Stop();
        serverThread?.Join(500);
    }
}
