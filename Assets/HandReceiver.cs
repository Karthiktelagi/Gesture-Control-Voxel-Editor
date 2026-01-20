using UnityEngine;
using System.Net;
using System.Net.Sockets;
using System.Text;
using System.Threading;

public class HandReceiver : MonoBehaviour
{
    UdpClient udp;
    Thread thread;

    public static Vector3 handPos = Vector3.zero;
    public static bool pinch = false;   // ✅ REQUIRED

    void Start()
    {
        udp = new UdpClient(5052);
        thread = new Thread(ReceiveData);
        thread.IsBackground = true;
        thread.Start();
    }

    void ReceiveData()
    {
        while (true)
        {
            IPEndPoint ep = new IPEndPoint(IPAddress.Any, 5052);
            byte[] data = udp.Receive(ref ep);
            string msg = Encoding.UTF8.GetString(data);

            // Expected format: x,y,z,pinch
            string[] v = msg.Split(',');

            if (v.Length >= 4)
            {
                handPos = new Vector3(
                    float.Parse(v[0]),
                    float.Parse(v[1]),
                    float.Parse(v[2])
                );

                pinch = v[3] == "1";
            }
        }
    }
}
