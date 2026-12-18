[Back to the main page](../mainPage.md)
---
# Commander-GATE system architecture

The architecture of the Commander-GATE project is seperated in three sections following the View Control Model patron. Each of the section have their own folder to keep the business logic seperated from the graphical interface. The Model folder's responsability is to generate the starting project and handled updated given by the Control API. The Control folder's responsability is to handle what the View demands and treat it accordingly. The View folder's responsability is to show the graphical interface to the user and output the users input to the Control.

## Project's file structure
```
src
├── Control
│   └── # Contains the API that connects the View of the system with the Model and other useful object to iteract with.
├── Model
│   ├── DynamicData
│   │   ├── Concreate
│   │   │   └── # Contains the Model objects that contains the data of the OpenGATE configuration
│   │   ├── Interface
│   │   │   └── # Contains the interfaces of the Model objects. It is also the interface of the Proxy Objects
│   │   └── Proxy
│   │       └── # Contains a read only version of the Model objects that the View can interact with.
│   └── StaticData
│       └── # Contains data that is not changed when the project is run. The yaml file describe the Model object parameters.
└── View
    ├── actions
    │   └── # Contains the objects that performs actions
    ├── helper
    │   └── # Contains the objects that offer helping functions
    ├── parameters 
    │   └── # Contains the parameters object and how to threat them (Some are custom widget, other are wrapper of already existing ones)
    ├── popups
    │   └── # Contains the objects that handles the pop ups window
    ├── sections
    │   └── # Contains the section object (Hierarchy, Inspector, Console) of the main window
    ├── MainWindow.py # Control the GUI of the project
    └── StyleSheets.py # Describes the style of certain widgets
```
## Model structure
Command-GATE Model is inspired by the OpenGATE 9.4 macro command structure. In OpenGATE 9.4, the macro commands can either be for the overall structure or for a specific element. For example, the macro command `/gate/run/initialize` is an overall command that is not attached to a specific element. On the other hand, the following commands are specifics.

```
(1) /gate/world/daughters/name Phantom
(2) /gate/world/daughters/insert box
(3) /gate/Phantom/setMaterial Water
```
The first (1) command creates a child volume name Phantom. The second (2) commands insert the child volume as a box volume. The third volume (3) is a specific command that interact directly to the *Phantom* volume. To see how to spot a specific command, the name of the volume is in the command itself. An overall command set a parameter in the simulation where as a specific command set a parameter of a specific object. (Ex.: Volume, Digitizer, Source, Output, Acquisition, System, ...)

With this structure in mind, commands related to specific object are grouped together for clarity. For example, the volume specific parameters are owned by volume objects. Digitizer specific parameters are owned by digitizer objects and so on.

The model is made up of two type of elements, GateObject and GateParameter. A GateObject's purpose is to form the structure of the model (the node of the tree) and own the GateParameter that is related to itself. The GateParameter's purpose is to hold the data related to the commands of the object. For example, the command `/gate/Phantom/setMaterial Water` has the data **Water**. In the model, a GateParameter would hold the data that the volume is made of water. This parameter would be own by the GateObject representing the phantom object.

Since the OpenGATE project has a lot of command to enable the user to customize the simulation as precisely has needed, the project uses a yaml configuration file that describe every parameter and how to fill it. The [Yaml Configuration](./yamlConfiguration.md) page offers further information on it.

The Model is structure in the following way :

```
root (GateTree)
├── gate
│   ├── systems
│   ├── physics
│   │   └── (0..n) process
│   ├── source (source folder)
│   │   └── (0..n) source
│   ├── actor (actor folder)
│   │   └── (0..n) actor
│   │       └── (0..n) filter 
│   ├── digitizer (digitizer folder)
│   │   └── (0..n) Singles
│   │       ├── adderComptPhoIdel
│   │       ├── adderCompton
│   │       ├── adder
│   │       ├── readout
│   │       ├── energyResolution
│   │       ├── timeResolution
│   │       ├── spatialResolution
│   │       ├── energyFraming
│   │       ├── clusterin
│   │       ├── efficiency
│   │       ├── pileup
│   │       ├── deadtime
│   │       ├── noise
│   │       ├── merger
│   │       ├── intrinsicResolution
│   │       ├── crosstalk
│   │       ├── buffer
│   │       ├── gridDiscretizator
│   │       ├── doIModel
│   │       ├── timeDelay
│   │       ├── multipleRejection
│   │       └── virtualSegmentation 
│   ├── output
│   ├── acquisition
│   ├── distributions (distribution folder)
│   │   └── (0..n) distribution
│   └── world
│       └── (0..n) childVolume (childVolume can have child volumes themselves so it forms a tree structure.)
└── vis
```
For the rest of this page, a parameter in the model will be identified by the absolute path of the GateObject owning it and the displayed label attached to it. For example, the GateParameter "**Systems Structure Type**" owned by the "*systems*" GateObject is identified with the `gate/systems/"Systems Structure Type" `

The root of the tree (**GateTree**) creates every GateObject and GateParameter needed during startup. All the methods are owned by the root to create new GateObject and GateParameter.

Since the model can only have one root, the GateTree object is a singleton. This helps the Control structure stay static and environment independant for the View structure. To have access to the Model, a simple GateTree() call is sufficient. The root of the Model contains the yaml configuration, its GateObject children, the list of materials available and every GateParameter that needs to be upda

### Dynamic structure
The OpenGATE project is a contextual simulation configuration. This means that the order in which the commands are written impacts the result of the simulation (In most cases, the simulation fails). This is not surprising, most programming language function that way. What is special in OpenGATE is that changes in parameters in one object of the simulation impacts many more objects elsewhere. This means that parameters of the model needs to update frequently to insure the right parameters.

For example, `gate/systems/"Systems Structure Type"` impacts what level values are available in the `gate/world/"Level selection"` GateParameter. The apostrophes are not included in the path. They are here to highlight the fact that the last node is seen as one element and not three elements seperated by spaces. The user needs to be careful when changing a parameter because the new value may invalidate previously changed data. The [Yaml Configuration](./yamlConfiguration.md) page offers more information on how the updates are handled.

Some parameters needs to reflects the available Gate Object structure available. For example, to create a digitizer, it needs to be paired with an attached volume. To do so, the model recursively check the volumes and filters those that aren't attached to the system and let the user decide which one to use as sensible detector. Other parameters use the same technique of recursive searching for more general uses. The distribution folder demonstrate this. Other types of parameter may need to use a user defined distribution. The model searches every distribution in the distribution folder for that purpose.

## Control structure
The control section's goal is to offer to the view decoupled action that acts directly on the model. There are a few file in the Control folder, but the most important one is the CTCommanderManager.py and ControlAPI.py. The first one is the project's manager and creates the view and the model. Since the control section is mostly static classes, there is no need to instanciate them. The second file's purpose is to offer the view an API to access the model. Since GateTree is a singleton, the static class does not need to receive the model as an argument and thus seperate the view from the model.

The ModelIterator class is used to allow the view to access each node of the model one at a time. An interface is available to decouple the concreate implementation from what the action is supposed to do. SignalBroker is a broker that implements dynamic publisher and subcriber for the parameters. This is used for attached volume dropdown and checkbox.

The Export folder contains the static class that creates the exported version for OpenGATE. As intuitive as it can be, the ExportOpenGate9 class export the Commander-GATE configuration to OpenGATE v9.4.2 and ExportOpenGate10 class export the same configuration to OpenGATE v10.1.2. 

## View structure
The view section is the graphical interface. The view section is a made with PyQt6 and has three sections. The overall model structure view (the hierarchy section), the configuration of a node/gate object (the inspector section) and the results (the console section). The first thing that the user will look at is the hierarchy section since it is the only section that is not empty.

### The hierarchy section
The hierarchy section contains the tree structure of the model (the root node is not shown because it is not related to any simulation configuration). Gate Objects where multiple instances are possible like process, source, actor, digitizer and distribution are available in their specific folders. The volume are also structured in a tree structure where the world volume is the root of the volume structure and its children volume are below it in the hierarchy section and inside the parent's volume in the simulation. The systems, output and acquisition are stand alone configuration block. Their configuration are simulation wide. The visualisation configuration are not under the **gate** gate object because the macro command used in the OpenGATE v9.4 does not start with the key word **gate**. 

In the hierarchy section, the volumes have a checkbox next to their name. This checkbox is used to determined if the volume is used in the simulation or not. A checked box indicate that the volume is present and the absence of it removes the volume from the simulation.

When selecting a node in the hierarchy tree structure, it is highlighted in a pale blue hue to indicate to the user that is has been chosen. Each time a gate object is added in the model, the hierarchy section updates itself. To do so, the hierarchy section takes a snapshot of the tree structure and memorise what element is expended, selected and the vertical scroll of section. 

### The inspector section
The Inspector section shows the gate parameter that are stored inside the selected gate object. This section is structered like a list. Each item in the list either has the purpose to order the presentation (seperater layout like **label** and **macro_label** type) or ask the users to precise the configuration (like any other type of gate parameter). For more information on the gate parameter, you can either check the [**How to navigate the interface**](../tutorial/navigateInterface.md) tutorial page or the [**View Details**](../documentation/viewDetails.md) documentation page. The inspector section is refreshed everytime the user change what node (gate object) is selected in the hierarchy section or when the user updates a parameter. It is important to update everytime, because as written before, some parameter depends on other and the only way for the inspector section to receive that change is to fetch information from the model.

### The console section
The console section shows log and other useful information about actions recently performed. A futur version of the Commander-GATE should show a description of the element that the cursor hovers. 

