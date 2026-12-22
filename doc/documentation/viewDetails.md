[Back to the main page](../mainPage.md)
---
# Commander-GATE view details

## Gate Parameter type
Gate Paramaters are data that the user can configure to specify the details of the OpenGATE simulation. Gate Parameters are accessible in the inspector section of the graphical interface. In this document, the different type of Gate Parameter that the user can interact with are explained. Most of the Gate Parameter follows this structures : The name of the gate parameter (displayedLabel) on the left and the input section on the right. The input section changes depending on the input type. The name of the gate parameter helps the user differentiate gate parameter. In some sense, it serves as a unique id for the gate parameter in the gate object.

<div align="center">
   <img src="../media/viewDetails_how_an_input_is_structured.png" alt="How an input is structured" width="50%">
   <p align="center">Here is shown how the name of the gate parameter and the input section is structured</p>
</div>

### text
The text input is used to aquired numerical information from the user. The text input box can only accepts numbers (either integer or float). Some input may offer a dropdown list for the user to chosen from a selected list of unit. For example, the text input *Theta Angle (Z Axis)* has only one input needed since an angle can be describe by one number, but the *Rotation Axis (X, Y, Z)* input needs three (3) inputs since rotation can be described has a vector. 

<div align="center">
   <img src="../media/viewDetails_text.png" alt="text input" width="50%">
   <p align="center">Text input examples</p>
</div>

### multiple_text
The multiple text input was created to provide the user a variable number of input that it could provide. Unlike the text input, which needs to know the number of integers or floats to show and be a none zero positive size, the multiple text input doesn't have that restriction. A multiple text input can have zero input and still be valid. As of now (2026), the multiple text input is used to select ID of particle either in the *TPS beam pencil* source or the *Particle ID* filter from any actor. You can imagine it as a set.

<div align="center">
   <img src="../media/viewDetails_multiple_text_example.png" alt="multiple text input" width="50%">
   <p align="center">Multiple text input examples</p>
</div>

### dropdown
A dropdown input offers the user a choice. In the example below, the user can choose between differente colors. Since the text input can only be numerical values, the dropdown input completes the data structured needed for the OpenGATE library by offering string options. A dropdown was chosen for string input since the main objective of this project is to reduce humain error in the configuration. Allowing the user to type any string value may result in unexpected result.

<div align="center">
   <img src="../media/viewDetails_dropdown.png" alt="dropdown input" width="50%">
   <p align="center">Dropdown input examples</p>
</div>

### checkbox
A checkbox input answers a Yes o No question. Should you use flat generation or not in the source configuration? That is the question (Thanks Shakespeare). A checkbox may also be used to indicate to the program if a certain configuration should be present or not. For example, each volume has an *Enable Rotational Movement* checkbox input. This input allows the program to export the rotational movement configuration if it is set to true and does nothing if set to false.

<div align="center">
   <img src="../media/viewDetails_checkbox.png" alt="checkbox input" width="50%">
   <p align="center">Checkbox input examples</p>
</div>

### select
A select input offers the user to select a file from its file system. The file chosen can either serve to purpose. Either the file will be read and the data be used in the configuration or the file will be writen to. In the example below, *ASCII output filename* select input suggests that the file chosen will be writen to since it is an output file. Like the dropdown input type, the select input type takes string input but it does not restrain the user to a predetermined set of entry. This offers the system to request user defined string like the name of the output file.

<div align="center">
   <img src="../media/viewDetails_select.png" alt="select input" width="50%">
   <p align="center">Select input examples</p>
</div>

### label
A label is NOT an input. It is a label (yeah, of course). The main purpose of a label is to structure the gate parameters in smaller sections to facilitate the configuration process. For example, the output has multiple sections with different output type (*ASCII Output*, *ROOT Output*, *ROOT Online Plotter*, *Sinogram Output* and *Image CT Output*) and each of the sections have its own label.

<div align="center">
   <img src="../media/viewDetails_label.png" alt="label seperator" width="50%">
   <p align="center">Label seperator examples</p>
</div>

### macro_dropdown
The macro dropdown is a variant of the [dropdown](#dropdown). The user can choose from a predetermined set of option. The only difference between a dropdown and macro_dropdown is how the macro (path variable in the gate parameter) is handled. The dropdown input has a static macro that stays the same no matter what the input is. The macro dropdown has a dynamic macro that adapts when the input changes.

<div align="center">
   <img src="../media/viewDetails_macro_dropdown.png" alt="macro dropdown input example" width="50%">
   <p align="center">Macro dropdown input example</p>
</div>

### material_dropdown
The material dropdown is a variant of the [dropdown](#dropdown). The user needs to define the material used by the system in a database file (.db) following the [OpenGATE v9.4 syntax](https://opengate.readthedocs.io/en/latest/materials.html) to do it. The program read the material file and produce a list containing each material name. This is primarly use for the material selection in volumes.

<div align="center">
   <img src="../media/viewDetails_material_dropdwon.png" alt="material dropdown input example" width="50%">
   <p align="center">Material dropdown input example</p>
</div>

### macro
The macro gate parameter type's purpose is to store context information that the user choses in other dialog boxes or other places. For example, when creating an actor, the actor type is stored in the macro. This is useful for the system to know these information in real time (like adding the right parameters to the gate object) and in the exporting phase. 

<div align="center">
   <img src="../media/viewDetails_macro.png" alt="macro gate parameter example" width="50%">
   <p align="center">Macro gate parameter example</p>
</div>

### attached_volume_checkbox
The attached volume checkbox is a [checkbox](#checkbox) variant. To the user, there is no difference between a normal checkbox and the attached volume checkbox. The main difference happens inside the program. A broker for publishers and subcribers handle the notification call for dynamic signal. In other words, the attached volume checkbox is a publisher that sends a signal when changed. This signal is then sent to every subcribers (in this case, the [attached volume dropdown](#attached_volume_dropdown)) to updates itself. The signal itself does not contain any information but the need to notify the subscribe of the change. 

<div align="center">
   <img src="../media/viewDetails_attached_volume_checkbox.png" alt="Attached volume checkbox input" width="50%">
   <p align="center">Attached volume checkbox input</p>
</div>

### dynamic_dropdown
The dynamic dropdown input is a [dropdown](#dropdown) variant. A dynamic dropdown refreshes his list of options to chose from when another input has been changed. For example, the *Level selection* input is a dynamic dropdown that updates itself when the *Systems Structure Type* from the gate object **systems** changes. The dynamic dropdown (a subscriber) has a path that contains another input (a publisher) value. The *Level selection* input get its list of option from the following path in the yaml configuration : gate/systems_components/**&0**/component where the **&0** represent the value of the *Systems Structure Type*. 

<div align="center">
   <img src="../media/viewDetails_dynamic_dropdown.png" alt="Dynamic dropdown input" width="50%">
   <p align="center">Dynamic dropdown input while the Systems Structure Type value is "scanner"</p>
</div>

### object_name_dropdown
The object name dropdown input is a [dropdown](#dropdown) variant. The object name dropdown obtains its list of options by passing trought every children of a specific gate object. The list contains every name of the gate objects. For example, a object name dropdown that has the top volume (world) as its starting gate object. This object name dropdown will have the gate object representing the world's name (world) but also all of its children volumes (volumeChild1 and volumeChild2). The resulting object name dropdown list of option is : world, volumeChild1 and volumeChild2. When a new gate object is added to the configuration, the object name dropdown receives a notification and updates itself.

Volume structure example:
```
world
├── volumeChild1
└── volumeChild2
```

<div align="center">
   <img src="../media/viewDetails_object_name_dropdown.png" alt="object name dropdown input" width="50%">
   <p align="center">Object name dropdown input</p>
</div>

### checkable_object_name_dropdown
The checkable object name dropdown is a [object name dropdown](#object_name_dropdown) variant. The main difference between the checkable version and the original object name dropdown is that the user can select multiple elements from the list. In the example below, the user can select any volume in the list. To select the items, the user needs to click the checkbox integrated in the list.

<div align="center">
   <img src="../media/viewDetails_checkable_object_name_dropdown.png" alt="checkable object name dropdown input" width="50%">
   <p align="center">Checkable object name dropdown input</p>
</div>

### children_name_dropdown
The children name dropdown is a [object name dropdown](#object_name_dropdown) variant. The main difference between the two is that the children name dropdown does not take into account the targeted gate object's name. This is useful when you want to get all children gate object's name out of a folder gate object. For example, to get all the distribution instances, you can use a children name dropdown and target the distribution folder gate object. The resulting dropdown list will have : distribution1, distribution2 and distribution3.

```
distribution_folder (not taken into account)
├── distribution1
├── distribution2
└── distribution3
```

<div align="center">
   <img src="../media/viewDetails_children_name_dropdown.png" alt="children name dropdown input" width="50%">
   <p align="center">Children name dropdown input</p>
</div>

### attached_volume_dropdown
The attached volume dropdown is a [dropdown](#dropdown) variant. The attached volume dropdown is directly link with the [attached volume checkbox](#attached_volume_checkbox). When an attached volume checkbox is changed, the signal that is generated by that change will notify the attached volume dropdown and update its list.

<div align="center">
   <img src="../media/viewDetails_attached_volume_dropdown.png" alt="attached volume dropdown input" width="50%">
   <p align="center">attached volume dropdown input</p>
</div>

### checkable_digitizer_detector_dropdown
The checkable digitizer detector dropdown is a [dropdown](#dropdown) variant. Like the checkabe object name dropdown, the checkable digitizer detector dropdown offers the user the possibility to select any number of options from the list. What is special about this input is that it creates new items out of combining the name of the digitizer and the detector. Each item in the list follows this format : {*digitizer name*}_{*detector name*}. For example, the image below shows an item derived from a digitizer (*Singles*) that has its detector on *world*.

<div align="center">
   <img src="../media/viewDetails_checkable_digitizer_detector_dropdown.png" alt="Checkable digitizer detector dropdown input" width="50%">
   <p align="center">Checkable digitizer detector dropdown input</p>
</div>

### dynamic_label
The dynamic lable is a [label](#label) variant. It served the same purpose as a label (seperate differents parts of the inspector section). The main difference is that the content of the label depends on other values made at runtime (i.e. it is not static). Most of the value that appear in dynamic label are macro input since they are not visible to the user. In the example below, the user made a volume filter for an actor. The *volumeFilter* word is stored in a macro gate parameter and then showed to the user in the dynamic label. This helps them keep in mind that the filter is of the type *volumeFilter*.

<div align="center">
   <img src="../media/viewDetails_dynamic_label.png" alt="dynamic label" width="50%">
   <p align="center">Dynamic label example</p>
</div>

### dynamic_object_name_dropdown
The dynamic object name dropdown is a [object name dropdown](#object_name_dropdown) variant. In the object name dropdown, the gate object targeted is static and configured in the yaml configuration. For the dynamic object name dropdown, the path to the targeted gate object is dynamic and contains values from other gate parameter input. For example, the readout volume can either be the detector volume or one of its children. The dynamic object name dropdown get the path to the detector volume from the digitizer gate object and then get the object name in the same fashion as the object name dropdown. In a sense, it is two indirections one followed by another.

<div align="center">
   <img src="../media/viewDetails_dynamic_object_name_dropdown.png" alt="dynamic object name dropdown" width="50%">
   <p align="center">Dynamic object name dropdown input</p>
</div>

## Hierarchy section implementation
The hierarchy section is (as of 2026) a QTreeWidget. In Qt, there are two big families of widget. One that stores and showes information and the other that only showes the information. To present a tree structure, a QTreeWidget has been chosen, but a QTreeView would be more suited for the task since we don't want to store information in the view structure. 

When there is an update to the tree structure (adding a new node, removing a node, changing the name of a node, ...), the hierarchy section goes into three steps : Saving context information, loading the new structure, load context information.

### Saving the context information
When the user clicks on nodes or expands them, context information is stored to reflect that interaction. There are three (3) key element that is stored when the user interacts with hierarchy section : Every node that is expanded, the node that is selected, and the vertical scroll.

### Loading the model
When the user interact with the structure, the changes are directly done on the model. When the model is updated, the hierarchy section removes all the data and reload each node one by one.

### Loading the context information
With the model loaded, the QTreeWidget is cleaned. That means that every expanded node is closed, no node is selected and the vertical scroll is reset to 0. With the context information saved before, the program is able to restructure the tree as it was. This is important because without it, updating the hierarchy section wouldn't be seamless.

### Optional node
Some nodes in the hierarchy structure have a checkbox next to it. This make it possible for the user to enable or disable a certain node. For example, the *world* node has a checkbox. This feature still needs to be worked on. One of the main problem is that the enable function is not stored in the model.

## Inspector section implementation
The inspector section contains the gate parameter that describes the node in the hierarchy section. The inspector section uses a QListView to show the gate parameter. At the top of the inspector widget, it tells the name of the node and allows the user to change it for most user defined gate object. Then, the QListView shows the gate parameters. Everytime the user interact with a gate parameter and that there has been a modification, the inspector section sends the updates to the model and updates itself. The function *populate* updates it.

Some node have special input row. These input row are used to add new gate object and other actions that impacts the hierarchy structure. Those special rows are defined in the *_maybe_add* function.


Plan for this page:
- Explain how the view is created
- Explain how the view is updated to reflect the user input
- Explain how the view is structure (hierarchy tree to reflect the parent child relationship)
