using UnityEngine;

public class VoxelBuilder : MonoBehaviour
{
    public GameObject voxelPrefab;   // drag prefab here
    public Transform cursor;          // drag Cursor here
    public float delay = 0.25f;

    float timer;

    void Update()
    {
        timer += Time.deltaTime;

        if (HandReceiver.pinch && timer > delay)
        {
            Instantiate(
                voxelPrefab,
                cursor.position,
                Quaternion.identity
            );

            timer = 0f;
        }
    }
}
