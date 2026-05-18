using System.Net;
using System.Net.Sockets;
using System.Text;
using System.Text.Json;

var listener = new TcpListener(IPAddress.Any, 9000);
listener.Start();
Console.WriteLine("C# socket server listening on port 9000");
Console.WriteLine("Run Python, then press C/R/T/Z or draw a gesture");

while (true)
{
    using var client = listener.AcceptTcpClient();
    Console.WriteLine("Python connected");
    using var stream = client.GetStream();
    using var reader = new StreamReader(stream, Encoding.UTF8);
    using var writer = new StreamWriter(stream, Encoding.UTF8) { AutoFlush = true };
    writer.WriteLine("{\"command\":\"SET_TRACKING_MODE\",\"payload\":{\"mode\":\"skeleton\"}}");
    while (client.Connected)
    {
        var line = reader.ReadLine();
        if (string.IsNullOrWhiteSpace(line))
        {
            break;
        }
        Console.WriteLine("Received from Python:");
        Console.WriteLine(line);
        try
        {
            using var doc = JsonDocument.Parse(line);
            var root = doc.RootElement;
            var command = root.TryGetProperty("command", out var cmd) ? cmd.GetString() : "";
            var source = root.TryGetProperty("source", out var src) ? src.GetString() : "";
            Console.WriteLine($"Action in C#: source={source}, command={command}");
            if (command == "OPEN_MENU")
            {
                Console.WriteLine("C# response: Open Unity menu");
            }
            else if (command == "CHANGE_CONTENT")
            {
                Console.WriteLine("C# response: Change displayed content");
            }
            else if (command == "BACK")
            {
                Console.WriteLine("C# response: Back action");
            }
            else if (command == "CONTROL_AR_OBJECT")
            {
                Console.WriteLine("C# response: Move AR object");
            }
            else if (command == "ADAPT_INTERFACE")
            {
                Console.WriteLine("C# response: Adapt UI by context");
            }
            else if (command == "USER_LOGIN")
            {
                Console.WriteLine("C# response: Load user profile");
            }
        }
        catch
        {
            Console.WriteLine("Invalid JSON");
        }
    }
    Console.WriteLine("Python disconnected");
}
