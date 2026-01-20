using UnityEngine;

public class CursorController : MonoBehaviour
{
    public float scale = 5f;

    void Update()
    {
        Vector3 hand = HandReceiver.handPos;

        // Map hand space to world space
        transform.position = new Vector3(
            hand.x * scale,
            hand.y * scale,
            hand.z * scale
        );
    }
}
