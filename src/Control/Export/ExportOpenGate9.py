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

        ### Generate all the distribution
        distributionToSee = list(gateTree.getObjectFromGateObjectPath(gateTree, gateTree._getYamlData("gate/object_path/DISTRIBUTIONS/object_path")).children.values())

        for distribution in distributionToSee:
            file.write(f"{tabulation}### GENERATING DISTRIBUTION {distribution.name} ###\n\n")
            file.write(ExportOpenGate9._addDistribution(distribution, tabulation))
            file.write(f"\n{tabulation}### FINISHED GENERATING DISTRIBUTION {distribution.name} ###\n")
            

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

        while len(processObjects) > 0:
            process = processObjects.pop(0)
        
            file.write(f"{tabulation}### GENERATING PROCESS {process.name} ###\n\n")
            file.write(ExportOpenGate9._addProcess(process, tabulation))
            file.write(f"\n{tabulation}### FINISHED GENERATING PROCESS {process.name} ###\n")

        file.write(f"\n{tabulation}### FINISHED GENERATING PHYSICS CONFIGURATION ###\n")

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

        ### Initialize the simulation
        file.write(f"{tabulation}### INITIALIZE THE SIMULATION ###\n\n")
        file.write(f"{tabulation}/gate/run/initialize\n")
        file.write(f"\n{tabulation} ### FINISHED INITIALIZE THE SIMULATION ### \n")

        ### Setup the sources
        sourceToSee = list(gateTree.getObjectFromGateObjectPath(gateTree, gateTree._getYamlData("gate/object_path/SOURCE/object_path")).children.values())
        
        while len(sourceToSee) > 0:
            source = sourceToSee.pop(0)
        
            file.write(f"{tabulation}### GENERATING SOURCE {source.name} ###\n\n")
            file.write(ExportOpenGate9._addSource(source, tabulation))
            file.write(f"\n{tabulation}### FINISHED GENERATING SOURCE {source.name} ###\n")

        ### Setup the output
        output = gateTree.getObjectFromGateObjectPath(gateTree, gateTree._getYamlData("gate/object_path/OUTPUT/object_path"))

        file.write(f"{tabulation}### GENERATING OUTPUT CONFIGURATION ###\n\n")
        file.write(ExportOpenGate9._addOutput(output, tabulation))
        file.write(f"\n{tabulation}### FINISHED GENERATING OUTPUT CONFIGURATION ###\n")

        ### Setup the acquisition
        acquisition = gateTree.getObjectFromGateObjectPath(gateTree, gateTree._getYamlData("gate/object_path/ACQUISITION/object_path"))
        
        file.write(f"{tabulation}### GENERATING ACQUISITION CONFIGURATION ###\n\n")
        file.write(ExportOpenGate9._addAcquisition(acquisition, tabulation))
        file.write(f"\n{tabulation}### FINISHED GENERATING ACQUISITION CONFIGURATION ###\n")

        file.close()



    @staticmethod
    def _addDistribution(gateObject: GateObjectInterface, tab: str) -> str:
        result = ""
        prefix = f"{tab}/gate/distributions/{gateObject.name}"
        distributionType = gateObject.param["Distribution type"].valueList[0]

        result += f"{tab}/gate/distributions/name {gateObject.name}\n"
        result += f"{tab}/gate/distributions/insert {distributionType}"

        for param in list(gateObject.param.values()):
            if param.displayedLabel == "File in 2D matrix format":
                if param.valueList[0]:
                    result += f"{prefix}/readMatrix2d\n"
                else:
                    result += f"{prefix}/read\n"
                    
            if param.path:
                result += ExportOpenGate9._addInput(prefix, gateObject, param.displayedLabel)


        return result

    @staticmethod
    def _addVolume(gateObject: GateObjectInterface, tab: str) -> str:
        result = ""
        prefix = f"{tab}/gate/{gateObject.name}"

        if gateObject.name != "world":
            result += f"{tab}/gate/{gateObject.parent.name}/name {gateObject.name}\n"
            result += f"{tab}/gate/{gateObject.parent.name}/daugthers/insert {gateObject.param["Shape of the Volume"]}\n"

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

        result += f"{tab}/name/physics/addPhysicsList {gateObject.param["Physics List"].valueList[0]}\n"

        return result

    @staticmethod
    def _addProcess(gateObject: GateObjectInterface, tab: str) -> str:
        result = ""

        if gateObject.param["Enable process"].valueList[0]:
            processType = gateObject.param["Process"].valueList[0]
            particleType = gateObject.param["Particle"].valueList[0]

            result += f"{tab}/gate/physics/addProcess {processType} {particleType}"

            model = gateObject.param["Model"].valueList[0]
            dataSet = gateObject.param["DataSet"].valueList[0]

            if model != " - ":

                result += f"{tab}/gate/physics/processes/{processType}/setModel {model} {particleType}\n"
                if gateObject.param["Enable Energy Max"].valueList[0]:
                    result += f"{tab}/gate/physics/processes/{processType}/{model}/setEmax {gateObject.param["Maximal Energy"].valueList[0]} {gateObject.param["Maximal Energy"].inputType[gateObject.param["Maximal Energy"].defaultUnitIndex]} {particleType}\n"
                if gateObject.param["Enable Energy Min"].valueList[0]:
                    result += f"{tab}/gate/physics/processes/{processType}/{model}/setEmax {gateObject.param["Minimal Energy"].valueList[0]} {gateObject.param["Minimal Energy"].inputType[gateObject.param["Minimal Energy"].defaultUnitIndex]} {particleType}\n"
        return result


    @staticmethod
    def _addSource(gateObject: GateObjectInterface, tab: str) -> str:
        result = ""

        sourceType = gateObject.param["Source Type"].valueList[0]
        result += f"{tab}/gate/source/addSource {gateObject.name} {sourceType}"
        prefix = f"{tab}/gate/source/{gateObject.name}"

        positroniumLifetimeType = ""
        positroniumFractionType = ""

        for param in list(gateObject.param.values()):
            if param.displayedLabel == "Positronium lifetime (type)":
                positroniumLifetimeType = param.valueList[0]
            elif param.displayedLabel == "Positronium Fraction (type)":
                positroniumFractionType = param.valueList[0]
            elif param.displayedLabel == "Positronium lifetime (time)":
                result += f"{prefix}/setPositroniumLifetime {positroniumLifetimeType} {param.valueList[0]} {param.unitList[param.defaultUnitIndex]}\n"
            elif param.displayedLabel == "Positronium Fraction (probability)":
                result += f"{prefix}/setPositroniumFraction {positroniumFractionType} {param.valueList[0]} {param.unitList[param.defaultUnitIndex]}\n"

            elif param.path:
                result += ExportOpenGate9._addInput(prefix, gateObject, param.displayedLabel)
            
        return result

    @staticmethod
    def _addActor(gateObject: GateObjectInterface, tab: str) -> str:
        result = ""

        actorType = gateObject.param["Actor Type"].valueList[0]
        result += f"{tab}/gate/actor/addActor {actorType} {gateObject.name}\n"
        prefix = f"{tab}/gate/actor/{gateObject.name}"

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
        if gateObject.param["Disable entire Digitizer"].valueList[0]:
            sensibleDetectorPath = gateObject.param["Detector Volume Path"].valueList[0]
            sensibleDetector = gateObject.getObjectFromGateObjectPath(sensibleDetectorPath)

            digitizerType = gateObject.param["Digitizer Type"].valueList[0]

            prefix = f"/gate/digitizerMgr/{sensibleDetector.name}/{digitizerType}/{gateObject.name}"

            result += f"{prefix}/setInputCollection {gateObject.name}_{sensibleDetector.name}\n"

            for module in list(gateObject.children.values()):
                if module.param["Use this module"].valueList[0]:
                    result += f"{prefix}/insert {module.name}\n"

                    linearLaw = False
                    axisType = " - "
                    if module.name == "pileup":
                        if module.param["Use Pile Up Volume"].valueList[0]:
                            result += ExportOpenGate9._addInput(f"{prefix}/{module.name}", module, "Pile Up Volume")
                            result += ExportOpenGate9._addInput(f"{prefix}/{module.name}", module, "Pile Up Time")
                        else:
                            result += ExportOpenGate9._addInput(f"{prefix}/{module.name}", module, "Depth")
                            
                    else:
                        for param in list(module.param.values()):
                            if param.displayedLabel == "Use linear law":
                                linearLaw = param.valueList[0]
                            elif param.displayedLabel == "Slope" and not linearLaw:
                                continue

                            elif param.displayedLabel == "Axis Name":
                                axisType = param.valueList[0]
                            elif param.displayedLabel == "Distribution":
                                if axisType == " - ":
                                    continue
                                axisList = list(axis)
                                dimensionSuffix = ""
                                if len(axisList) == 2:
                                    dimensionSuffix = "2D"
                                for axis in axisList:
                                    result += f"{prefix}/{module.name}/fwhm{axis}distrib{dimensionSuffix} {param.valueList[0]}\n"

                            elif param.displayedLabel == "Enable Level (1 to 5)":
                                nbLevel = len(sensibleDetector.param["Level selection"].unitList)
                                for level in range(nbLevel):
                                    parameterPrefix = "enable" if param.valueList[level] else "disable"
                                    result += f"{prefix}/{module.name}/{parameterPrefix}Level {level + 1}\n"

                            if param.path:
                                result += ExportOpenGate9._addInput(f"{prefix}/{module.name}", module, param.displayedLabel)

        return result

    @staticmethod
    def _addOutput(gateObject: GateObjectInterface, tab: str) -> str:
        result = ""
        prefix = f"{tab}/gate/output"
        listPlots = ""
        systemType = gateObject.getObjectFromGateObjectPath("/gate/systems").param["Systems Structure Type"].valueList[0]

        for param in list(gateObject.param.values()):
            if param.path.startswith("sinogram"):
                if systemType == "ecatAccel":
                    param.path = param.path.replace("sinogram", "sinoAccel")
                elif systemType != "ecat":
                    continue

            if param.displayedLabel == "Coincidence mask (0/1 …)" or param.displayedLabel == "Single mask (0/1 …)":
                result += f"{prefix}/{param.path} {" ".join(list(param.valueList[0]))}\n"
            elif param.displayedLabel == "Enable ASCII output" or param.displayedLabel == "Enable ROOT ouput" or param.displayedLabel == "Enable Sinogram output" or param.displayedLabel == "Enable Image CT output":
                if param.valueList[0]:
                    result += f"{prefix}/{param.path}\n"
            elif param.displayedLabel == "Enable ROOT online plotter":
                if param.valueList[0]:
                    result += f"{prefix}/{param.path}\n"
                    listPlots = f"{tab}# To show plots, you need to add \"addPlot\" command\n{tab}/gate/output/plotter/listPlots\n"
            elif len(param.displayedLabel.rsplit("/", 1)) >= 2:
                if param.displayedLabel.rsplit("/", 1)[1] == "setFileName":
                    result += f"{prefix}/{param.path} {param.valueList[0].rsplit("/",1)[1]}\n"
                elif param.path:
                    result += ExportOpenGate9._addInput(prefix, gateObject, param.displayedLabel)

            elif param.path:
                result += ExportOpenGate9._addInput(prefix, gateObject, param.displayedLabel)

        result += listPlots
        return result
        


    @staticmethod
    def _addAcquisition(gateObject: GateObjectInterface, tab: str) -> str:
        result = ""

        prefix = f"{tab}/gate"
        useTimeSlice = False
        seedMode = "default"

        for param in list(gateObject.param.values()):
            if param.displayedLabel == "Use slice times from file":
                useTimeSlice = param.valueList[0]
            elif param.displayedLabel == "Read slice times (file)":
                if useTimeSlice:
                    result += ExportOpenGate9._addInput(prefix, gateObject, param.displayedLabel)
            elif param.displayedLabel == "Seed mode":
                seedMode = param.valueList[0]
            elif param.displayedLabel == "Manual seed (0..900000000)":
                if seedMode == "manual":
                    result += ExportOpenGate9._addInput(prefix, gateObject, param.displayedLabel)
                else:
                    result += f"{prefix}/random/setEngineSeed {seedMode}"
            
            elif param.path:
                result += ExportOpenGate9._addInput(prefix, gateObject, param.displayedLabel)
            
        result += f"{prefix}/application/start\n"
        return result


    @staticmethod
    def _addTextInput(prefix : str, gateObject: GateObjectInterface, parameterLabel: str) -> str:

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
    def _addSelectInput(prefix : str, gateObject: GateObjectInterface, parameterLabel: str) -> str:
        return f"{prefix}/{parameterLabel} {gateObject.param[parameterLabel].valueList[0]}"

    @staticmethod
    def _addDropdownInput(prefix : str, gateObject: GateObjectInterface, parameterLabel: str) -> str:
        if gateObject.param[parameterLabel].valueList[0] == " - ":
            return ""
        return f"{prefix}/{parameterLabel} {gateObject.param[parameterLabel].valueList[0]}"

    @staticmethod
    def _addCheckboxInput(prefix : str, gateObject: GateObjectInterface, parameterLabel: str) -> str:
        return f"{prefix}/{parameterLabel} {str(gateObject.param[parameterLabel].valueList[0]).lower()}"

    @staticmethod
    def _addMultipleTextInput(prefix : str, gateObject: GateObjectInterface, parameterLabel: str) -> str:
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
    def _addCheckableDropdownInput(prefix : str, gateObject: GateObjectInterface, parameterLabel: str) -> str:
        result = ""
        for input in gateObject.param[parameterLabel].valueList[0]:
            result += f"{prefix}/{parameterLabel} {input}\n"
        return result

    @staticmethod
    def _addInput(prefix: str, gateObject: GateObjectInterface, parameterLabel: str) -> str:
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
