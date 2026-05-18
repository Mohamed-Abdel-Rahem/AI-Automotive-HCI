using UnityEngine;

public class GestureActionRouter : MonoBehaviour
{
    public GameObject circularMenu;
    public GameObject arRoot;
    public Renderer adaptiveRenderer;

    public void Handle(PythonCommand command)
    {
        if (command == null) return;
        switch (command.command)
        {
            case "OPEN_MENU":
                SetMenu(true);
                break;
            case "CLOSE_MENU":
                SetMenu(false);
                break;
            case "SELECT_MENU_ITEM":
                Debug.Log("Selected menu item from Python");
                break;
            case "BACK":
                SetMenu(false);
                break;
            case "CHANGE_CONTENT":
                Debug.Log("Change content command received");
                break;
            case "OPEN_AR_SCENE":
                SetAr(true);
                break;
            case "CONTROL_AR_OBJECT":
                SetAr(true);
                MoveArObject(command.payload != null ? command.payload.shape : "");
                break;
            case "MARKER_LOGIN":
            case "USER_LOGIN":
            case "FACE_LOGIN":
                Debug.Log("User identified: " + command.source);
                break;
            case "GAZE_LAYOUT":
                MoveLayout(command.payload != null ? command.payload.direction : "center");
                break;
            case "ADAPT_INTERFACE":
                ApplyAdaptiveColor(command.payload != null ? command.payload.emotion : "neutral");
                break;
            case "OBJECT_TRAJECTORY":
            case "LASER_TRAJECTORY":
            case "SKELETON_TRAJECTORY":
                Debug.Log(command.source + " trajectory classified");
                break;
        }
    }

    private void SetMenu(bool open)
    {
        if (circularMenu != null) circularMenu.SetActive(open);
    }

    private void SetAr(bool open)
    {
        if (arRoot != null) arRoot.SetActive(open);
    }

    private void MoveLayout(string direction)
    {
        if (circularMenu == null) return;
        var pos = circularMenu.transform.localPosition;
        pos.x = direction == "left" ? -220f : direction == "right" ? 220f : 0f;
        circularMenu.transform.localPosition = pos;
    }

    private void ApplyAdaptiveColor(string emotion)
    {
        if (adaptiveRenderer == null) return;
        var color = Color.white;
        if (emotion == "happy") color = new Color(1f, 0.85f, 0.25f);
        else if (emotion == "sad") color = new Color(0.35f, 0.55f, 0.9f);
        else if (emotion == "angry") color = new Color(0.9f, 0.25f, 0.25f);
        adaptiveRenderer.material.color = color;
    }

    private void MoveArObject(string shape)
    {
        if (arRoot == null || arRoot.transform.childCount == 0) return;
        var target = arRoot.transform.GetChild(0);
        if (shape == "Circle") target.Rotate(Vector3.up, 25f);
        else if (shape == "Square") target.localScale *= 1.05f;
        else if (shape == "Triangle") target.position += Vector3.up * 0.15f;
        else if (shape == "Zigzag") target.position += Vector3.right * 0.2f;
    }
}
