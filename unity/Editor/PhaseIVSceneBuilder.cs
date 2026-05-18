#if UNITY_EDITOR
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;

public static class PhaseIVSceneBuilder
{
    [MenuItem("Phase IV/Build Demo Scene")]
    public static void BuildDemoScene()
    {
        var scene = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);

        var cameraObject = new GameObject("Main Camera");
        var camera = cameraObject.AddComponent<Camera>();
        cameraObject.tag = "MainCamera";
        cameraObject.transform.position = new Vector3(0, 1.5f, -6);
        cameraObject.transform.rotation = Quaternion.Euler(12, 0, 0);
        camera.clearFlags = CameraClearFlags.SolidColor;
        camera.backgroundColor = new Color(0.05f, 0.06f, 0.07f);

        var lightObject = new GameObject("Directional Light");
        var light = lightObject.AddComponent<Light>();
        light.type = LightType.Directional;
        light.intensity = 1.2f;
        lightObject.transform.rotation = Quaternion.Euler(45, -25, 0);

        var arRoot = new GameObject("AR Root");
        arRoot.SetActive(false);

        var carCube = GameObject.CreatePrimitive(PrimitiveType.Cube);
        carCube.name = "Interactive AR Object";
        carCube.transform.SetParent(arRoot.transform);
        carCube.transform.position = new Vector3(0, 0.7f, 1.8f);
        carCube.transform.localScale = new Vector3(1.8f, 0.7f, 3.0f);

        var markerSphere = GameObject.CreatePrimitive(PrimitiveType.Sphere);
        markerSphere.name = "Marker Opened AR Model";
        markerSphere.transform.SetParent(arRoot.transform);
        markerSphere.transform.position = new Vector3(2.2f, 1.0f, 1.8f);
        markerSphere.transform.localScale = Vector3.one * 0.8f;

        var menu = new GameObject("Unity Circular Menu");
        menu.SetActive(false);
        for (var i = 0; i < 6; i++)
        {
            var item = GameObject.CreatePrimitive(PrimitiveType.Cylinder);
            item.name = "Menu Item " + (i + 1);
            item.transform.SetParent(menu.transform);
            var angle = i * Mathf.PI * 2f / 6f;
            item.transform.position = new Vector3(Mathf.Cos(angle) * 2f, Mathf.Sin(angle) * 2f + 1.6f, 0);
            item.transform.localScale = new Vector3(0.35f, 0.05f, 0.35f);
        }

        var adaptivePanel = GameObject.CreatePrimitive(PrimitiveType.Quad);
        adaptivePanel.name = "Adaptive UI Color Panel";
        adaptivePanel.transform.position = new Vector3(0, 3.2f, 1.5f);
        adaptivePanel.transform.localScale = new Vector3(3.8f, 1f, 1f);

        var serverObject = new GameObject("Python Command Server");
        var server = serverObject.AddComponent<UnityCommandServer>();
        var router = serverObject.AddComponent<GestureActionRouter>();
        server.actionRouter = router;
        router.circularMenu = menu;
        router.arRoot = arRoot;
        router.adaptiveRenderer = adaptivePanel.GetComponent<Renderer>();

        EditorSceneManager.SaveScene(scene, "Assets/PhaseIVDemoScene.unity");
        AssetDatabase.SaveAssets();
        Debug.Log("Phase IV demo scene created at Assets/PhaseIVDemoScene.unity");
    }
}
#endif
