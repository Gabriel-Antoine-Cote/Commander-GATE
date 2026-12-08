from src.Model.DynamicData.Concreate.GateTree import GateTree
from src.Model.DynamicData.Interface.GateObjectInterface import GateObjectInterface
from src.Model.DynamicData.Interface.GateParameterInterface import GateParameterInterface

import numpy as np
from scipy.spatial.transform import Rotation

class ExportOpenGate9():

    @staticmethod
    def export(filePath: str):
        gateTree = GateTree()

        file = open(filePath, "w")

        # Setup the file
        file.write("""""")
        tabulation = ""

        ### Generate all the volumes
        volumeToSee = [gateTree.getObjectFromGateObjectPath(gateTree, gateTree._getYamlData("gate/object_path/WORLD/object_path"))]
        
        while len(volumeToSee) > 0:
            volume = volumeToSee.pop(0)
            volumeToSee += list(volume.children.values())

            file.write(f"{tabulation}### GENERATING VOLUME {volume.name} ###\n\n")
            file.write(ExportOpenGate9._addVolume(volume, tabulation))
            file.write(f"\n{tabulation}### FINISHED GENERATING VOLUME {volume.name} ###\n")

        ### Setup the physics
        physicsObject = gateTree.getObjectFromGateObjectPath(gateTree, gateTree._getYamlData("gate/object_path/PHYSICS/object_path"))
        physicsName = physicsObject.param["Physics List"].valueList[0]
        if physicsName == " - ":
            physicsName = "FTFP_BERT"
        file.write(f"{tabulation}### GENERATING PHYSICS CONFIGURATION ###\n\n")
        file.write(ExportOpenGate9._addPhysic(physicsObject, tabulation))

        processObjects = list(physicsObject.children.values())

        while len(sourceToSee) > 0:
            process = processObjects.pop(0)
        
            file.write(f"{tabulation}### GENERATING PROCESS {process.name} ###\n\n")
            file.write(ExportOpenGate9._addProcess(process, tabulation))
            file.write(f"\n{tabulation}### FINISHED GENERATING PROCESS {process.name} ###\n")

        file.write(f"\n{tabulation}### FINISHED GENERATING PHYSICS CONFIGURATION ###\n")

        ### Setup the sources
        sourceToSee = list(gateTree.getObjectFromGateObjectPath(gateTree, gateTree._getYamlData("gate/object_path/SOURCE/object_path")).children.values())
        
        while len(sourceToSee) > 0:
            source = sourceToSee.pop(0)
        
            file.write(f"{tabulation}### GENERATING SOURCE {source.name} ###\n\n")
            file.write(ExportOpenGate9._addSource(source, tabulation))
            file.write(f"\n{tabulation}### FINISHED GENERATING SOURCE {source.name} ###\n")

        ### Setup the actors

        actorToSee = list(gateTree.getObjectFromGateObjectPath(gateTree, gateTree._getYamlData("gate/object_path/ACTOR/object_path")).children.values())

        while len(actorToSee) > 0:
            actor = actorToSee.pop(0)

            file.write(f"{tabulation}### GENERATING ACTOR {actor.name} ###\n\n")
            file.write(ExportOpenGate9._addActor(actor, tabulation))

            filterToSee = list(actor.children.values())
            while len(filterToSee) > 0:
                filterObject = filterToSee.pop(0)

                file.write(f"{tabulation}### GENERATING FILTER {filterObject.name} ###\n\n")
                file.write(ExportOpenGate9._addFilter(filterObject, tabulation))
                file.write(f"\n{tabulation}### FINISHED GENERATING ACTOR {filterObject.name} ###\n")  
                
            file.write(f"\n{tabulation}### FINISHED GENERATING ACTOR {actor.name} ###\n")
            

        digitizerToSee = list(gateTree.getObjectFromGateObjectPath(gateTree, gateTree._getYamlData("gate/object_path/DIGITIZER/object_path")).children.values())

        while len(digitizerToSee) > 0:
            digitizer = digitizerToSee.pop(0)
        
            file.write(f"{tabulation}### GENERATING DIGITIZER {digitizer.name} ###\n\n")
            file.write(ExportOpenGate9._addSource(digitizer, tabulation))
            file.write(f"\n{tabulation}### FINISHED GENERATING DIGITIZER {digitizer.name} ###\n")

        output = gateTree.getObjectFromGateObjectPath(gateTree, gateTree._getYamlData("gate/object_path/OUTPUT/object_path"))

        file.write(f"{tabulation}### GENERATING OUTPUT CONFIGURATION ###\n\n")
        file.write(ExportOpenGate9._addOutput(output, tabulation))
        file.write(f"\n{tabulation}### FINISHED GENERATING OUTPUT CONFIGURATION ###\n")

        acquisition = gateTree.getObjectFromGateObjectPath(gateTree, gateTree._getYamlData("gate/object_path/ACQUISITION/object_path"))
        
        file.write(f"{tabulation}### GENERATING ACQUISITION CONFIGURATION ###\n\n")
        file.write(ExportOpenGate9._addAcquisition(acquisition, tabulation))
        file.write(f"\n{tabulation}### FINISHED GENERATING ACQUISITION CONFIGURATION ###\n")

        file.close()





    @staticmethod
    def _addVolume(gateObject: GateObjectInterface, tab: str) -> str:
        result = ""
        prefix = f"/gate/{gateObject.name}"

        if gateObject.name != "world":
            result += f"/gate/{gateObject.parent.name}/name {gateObject.name}\n"
            result += f"/gate/{gateObject.parent.name}/daugthers/insert {gateObject.param["Shape of the Volume"]}\n"

        movingType = []

        for param in list(gateObject.param.values()):
            if param.path:
                if param.path == "ring/enableAutoRotation":
                    if param.valueList[0]:
                        result += f"{prefix}/enableAutoRotation\n"
                    else:
                        result += f"{prefix}/disableAutoRotation\n"

                elif param.path == "placement/alignTo":
                    if param.valueList[0] == "X":
                        result += f"{prefix}/placement/alignToX\n"
                    elif param.valueList[0] == "Y":
                        result += f"{prefix}/placement/alignToY\n"
                    elif param.valueList[0] == "Z":
                        result += f"{prefix}/placement/alignToZ\n"

                elif param.path.startswith("moves/insert "):
                    if param.valueList[0]:
                        movingType.append(param.path.rsplit(" ", 1)[1])
                        result += f"{prefix}/{param.path}\n"

                elif not any([param.path.startswith(movingTypeString) for movingTypeString in movingType]):
                    # Skip this parameter
                    pass

                else:
                    result += ExportOpenGate9._addInput(prefix, gateObject, param.displayedLabel)
        
        return result

    @staticmethod
    def _addPhysic(gateObject: GateObjectInterface, tab: str) -> str:
        result = ""

        result += f"/name/physics/addPhysicsList {gateObject.param["Physics List"].valueList[0]}\n"

        return result

    @staticmethod
    def _addProcess(gateObject: GateObjectInterface, tab: str) -> str:
        result = ""

        if gateObject.param["Enable process"].valueList[0]:
            processType = gateObject.param["Process"].valueList[0]
            particleType = gateObject.param["Particle"].valueList[0]

            result += f"/gate/physics/addProcess {processType} {particleType}"

            model = gateObject.param["Model"].valueList[0]
            dataSet = gateObject.param["DataSet"].valueList[0]

            if model != " - ":

                result += f"/gate/physics/processes/{processType}/setModel {model} {particleType}\n"
                if gateObject.param["Enable Energy Max"].valueList[0]:
                    result += f"/gate/physics/processes/{processType}/{model}/setEmax {gateObject.param["Maximal Energy"].valueList[0]} {gateObject.param["Maximal Energy"].inputType[gateObject.param["Maximal Energy"].defaultUnitIndex]} {particleType}\n"
                if gateObject.param["Enable Energy Min"].valueList[0]:
                    result += f"/gate/physics/processes/{processType}/{model}/setEmax {gateObject.param["Minimal Energy"].valueList[0]} {gateObject.param["Minimal Energy"].inputType[gateObject.param["Minimal Energy"].defaultUnitIndex]} {particleType}\n"
        return result


    @staticmethod
    def _addSource(gateObject: GateObjectInterface, tab: str) -> str:
        result = ""

        

        return result

    @staticmethod
    def _addActor(gateObject: GateObjectInterface, tab: str) -> str:
        result = ""

        actorType = gateObject.param["Actor Type"].valueList[0]
        result += f"/gate/actor/addActor {actorType} {gateObject.name}\n"
        prefix = f"/gate/actor/{gateObject.name}"

        for param in list(gateObject.param.values()):
            if param.path:
                result += ExportOpenGate9._addInput(prefix, gateObject, param.displayedLabel)



        return result

    @staticmethod
    def _addFilter(gateObject: GateObjectInterface, tab: str) -> str:
        result = ""

        result += f"/gate/actor/{gateObject.parent.name}/addFilter {gateObject.param["Filter Type"].valueList[0]} {gateObject.name}\n"
        prefix = f"/gate/actor/{gateObject.parent.name}/{gateObject.name}"
        if gateObject.param["Invert Filter"].valueList[0]:
            result += f"{prefix}/invert\n"

        for param in list(gateObject.param.values()):
            if param.path:
                if param.path == "addParticlePDG":
                    for particle in param.value_list[0]:
                        result += f"{prefix}/addParticlePDG {particle}"
                else:
                    result += ExportOpenGate9._addInput(prefix, gateObject, param.displayedLabel)

        return result

    @staticmethod
    def _addDigitizer(gateObject: GateObjectInterface, tab: str) -> str:
        result = ""

        return result

    @staticmethod
    def _addOutput(gateObject: GateObjectInterface, tab: str) -> str:
        result = ""

        return result
        


    @staticmethod
    def _addAcquisition(gateObject: GateObjectInterface, tab: str) -> str:
        result = ""
        result += f"{tab}# The acquisition configuration needs to be specified for each volume it seems\n"

        return result


    @staticmethod
    def _addTextInput(prefix : str, gateObject: GateObjectInterface, parameterLabel: str):

        unit = gateObject.param[parameterLabel].defaultUnitIndex
        if unit != None:
            unit = gateObject.param[parameterLabel].unitList[unit]
            response = [f"{value}" for value in gateObject.param[parameterLabel].valueList] + [f"{unit}"]

        else:
            response = [f"{value}" for value in gateObject.param[parameterLabel].valueList]

        if len(response) >= 1:
            return f"{prefix}/{parameterLabel} {" ".join(response)}"
        else:
            return f"{prefix}/{parameterLabel} {response[0]}"


    @staticmethod
    def _addSelectInput(prefix : str, gateObject: GateObjectInterface, parameterLabel: str):
        return f"{prefix}/{parameterLabel} {gateObject.param[parameterLabel].valueList[0]}"

    @staticmethod
    def _addDropdownInput(prefix : str, gateObject: GateObjectInterface, parameterLabel: str):
        return f"{prefix}/{parameterLabel} {gateObject.param[parameterLabel].valueList[0]}"

    @staticmethod
    def _addCheckboxInput(prefix : str, gateObject: GateObjectInterface, parameterLabel: str):
        return f"{prefix}/{parameterLabel} {str(gateObject.param[parameterLabel].valueList[0]).lower()}"

    @staticmethod
    def _addMultipleTextInput(prefix : str, gateObject: GateObjectInterface, parameterLabel: str):
        result = ""
        unit = gateObject.param[parameterLabel].defaultUnitIndex
        if unit != None:
            unit = gateObject.param[parameterLabel].unitList[unit]
            for input in gateObject.param[parameterLabel].valueList[0]:
                result += f"{prefix}/{parameterLabel} {input} {unit}"
        else:
            for input in gateObject.param[parameterLabel].valueList[0]:
                result += f"{prefix}/{parameterLabel} {input}"
        return result

    @staticmethod
    def _addCheckableDropdownInput(prefix : str, gateObject: GateObjectInterface, parameterLabel: str):
        result = ""
        for input in gateObject.param[parameterLabel].valueList[0]:
            result += f"{prefix}/{parameterLabel} {input}\n"
        return result

    @staticmethod
    def _addInput(prefix: str, gateObject: GateObjectInterface, parameterLabel: str):
        inputFunc = {
            "text": ExportOpenGate9._addTextInput,
            "select": ExportOpenGate9._addSelectInput,
            "dropdown": ExportOpenGate9._addDropdownInput,
            "checkbox": ExportOpenGate9._addCheckboxInput,
            "macro": ExportOpenGate9._addDropdownInput,
            "multiple_text": ExportOpenGate9._addMultipleTextInput,
            "checkable_digitizer_detector_dropdown": ExportOpenGate9._addCheckableDropdownInput,
            "checkable_object_name_dropdown": ExportOpenGate9._addCheckableDropdownInput,
        }

        return inputFunc[gateObject.param[parameterLabel].inputType](prefix, gateObject, parameterLabel)
