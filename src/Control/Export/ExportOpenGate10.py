from src.Model.DynamicData.Concreate.GateTree import GateTree
from src.Model.DynamicData.Interface.GateObjectInterface import GateObjectInterface

import numpy as np
from scipy.spatial.transform import Rotation

class ExportOpenGate10():

    @staticmethod
    def export(filePath: str):
        gateTree = GateTree()

        file = open(filePath, "w")

        # Setup the file
        file.write(
        """\"\"\"This opengate 10 python configuration is generated via the Commander-GATE Interface.\"\"\"
        
import opengate as gate
from opengate.actors.filters import GateFilterBuilder
import numpy as np
from scipy.spatial.transform import Rotation
        
if __name__ == "__main__":
    sim = gate.Simulation()
""")
        tabulation = "    "

        ### Generate all the volumes
        volumeToSee = [gateTree.getObjectFromGateObjectPath(gateTree, gateTree._getYamlData("gate/object_path/WORLD/object_path"))]
        
        while len(volumeToSee) > 0:
            volume = volumeToSee.pop(0)
            volumeToSee += list(volume.children.values())

            file.write(f"{tabulation}### GENERATING VOLUME {volume.name} ###\n\n")
            file.write(ExportOpenGate10._addVolume(volume, tabulation))
            file.write(f"\n{tabulation}### FINISHED GENERATING VOLUME {volume.name} ###\n")

        ### Setup the physics
        physicsObject = gateTree.getObjectFromGateObjectPath(gateTree, gateTree._getYamlData("gate/object_path/PHYSICS/object_path"))
        physicsName = physicsObject.param["Physics List"].valueList[0]
        if physicsName == " - ":
            physicsName = "FTFP_BERT"
        file.write(f"{tabulation}### GENERATING PHYSICS CONFIGURATION ###\n\n")
        file.write(f"{tabulation}sim.physics_manager.physics_list_name = \"{physicsName}\"\n")
        file.write(f"\n{tabulation}### FINISHED GENERATING PHYSICS CONFIGURATION ###\n")

        ### Setup the sources
        sourceToSee = list(gateTree.getObjectFromGateObjectPath(gateTree, gateTree._getYamlData("gate/object_path/SOURCE/object_path")).children.values())
        
        while len(sourceToSee) > 0:
            source = sourceToSee.pop(0)
        
            file.write(f"{tabulation}### GENERATING SOURCE {source.name} ###\n\n")
            file.write(ExportOpenGate10._addSource(source, tabulation))
            file.write(f"\n{tabulation}### FINISHED GENERATING SOURCE {source.name} ###\n")

        ### Setup the actors

        actorToSee = list(gateTree.getObjectFromGateObjectPath(gateTree, gateTree._getYamlData("gate/object_path/ACTOR/object_path")).children.values())

        while len(actorToSee) > 0:
            actor = actorToSee.pop(0)

            file.write(f"{tabulation}### GENERATING ACTOR {actor.name} ###\n\n")
            file.write(ExportOpenGate10._addActor(actor, tabulation))
            file.write(f"{tabulation}filter_{actor.name} = GateFilterBuilder()")

            filterToSee = list(actor.children.values())
            while len(filterToSee) > 0:
                filterObject = filterToSee.pop(0)

                file.write(f"{tabulation}### GENERATING FILTER {filterObject.name} ###\n\n")
                file.write(ExportOpenGate10._addFilter(filterObject, tabulation))
                file.write(f"\n{tabulation}### FINISHED GENERATING ACTOR {filterObject.name} ###\n")  
                             
            file.write(f"{tabulation}actor_{actor.name}.filter = filter_{actor.name}\n")
            file.write(f"\n{tabulation}### FINISHED GENERATING ACTOR {actor.name} ###\n")
            

        digitizerToSee = list(gateTree.getObjectFromGateObjectPath(gateTree, gateTree._getYamlData("gate/object_path/DIGITIZER/object_path")).children.values())

        while len(digitizerToSee) > 0:
            digitizer = digitizerToSee.pop(0)
        
            file.write(f"{tabulation}### GENERATING DIGITIZER {digitizer.name} ###\n\n")
            file.write(ExportOpenGate10._addSource(digitizer, tabulation))
            file.write(f"\n{tabulation}### FINISHED GENERATING DIGITIZER {digitizer.name} ###\n")

        output = gateTree.getObjectFromGateObjectPath(gateTree, gateTree._getYamlData("gate/object_path/OUTPUT/object_path"))

        file.write(f"{tabulation}### GENERATING OUTPUT CONFIGURATION ###\n\n")
        file.write(ExportOpenGate10._addOutput(output, tabulation))
        file.write(f"\n{tabulation}### FINISHED GENERATING OUTPUT CONFIGURATION ###\n")

        acquisition = gateTree.getObjectFromGateObjectPath(gateTree, gateTree._getYamlData("gate/object_path/ACQUISITION/object_path"))
        
        file.write(f"{tabulation}### GENERATING ACQUISITION CONFIGURATION ###\n\n")
        file.write(ExportOpenGate10._addAcquisition(acquisition, tabulation))
        file.write(f"\n{tabulation}### FINISHED GENERATING ACQUISITION CONFIGURATION ###\n")

        file.close()





    @staticmethod
    def _addVolume(gateObject: GateObjectInterface, tab: str) -> str:
        result = ""
        volumeVariable = f"{tab}volume_{gateObject.name}"

        match gateObject.param["Shape of the Volume"].valueList[0]:
            case "box":
                result += f"{volumeVariable} = gate.geometry.volumes.BoxVolume(name=\"{gateObject.name}\")\n"
            case "hexagon":
                result += f"{volumeVariable} = gate.geometry.volumes.HexagonVolume(name=\"{gateObject.name}\")\n"
            case "cone":
                result += f"{volumeVariable} = gate.geometry.volumes.ConsVolume(name=\"{gateObject.name}\")\n"
            # TODO : Find what is the closest to a polyhedra
            case "polyhedra":
                pass
            case "sphere":
                result += f"{volumeVariable} = gate.geometry.volumes.SphereVolume(name=\"{gateObject.name}\")\n"
            case "cylinder":
                result += f"{volumeVariable} = gate.geometry.volumes.TubsVolume(name=\"{gateObject.name}\")\n"
            case "tet-mesh-box":
                result += f"{volumeVariable} = gate.geometry.volumes.TesselatedVolume(name=\"{gateObject.name}\")\n"
        result += f"{tab}sim.add_volume(volume_{gateObject.name})\n"
        
        # TODO : Check what happens for the world volume object
        if gateObject.parent.name != "gate":
            result += f"{volumeVariable}.mother = {gateObject.parent.name}\n"

        
        match gateObject.param["Shape of the Volume"].valueList[0]:
            case "box":
                result += ExportOpenGate10._addTextInput(f"{volumeVariable}.size[0]", gateObject, "X Length")
                result += ExportOpenGate10._addTextInput(f"{volumeVariable}.size[1]", gateObject, "Y Length")
                result += ExportOpenGate10._addTextInput(f"{volumeVariable}.size[2]", gateObject, "Z Length")
            case "hexagon":
                result += ExportOpenGate10._addTextInput(f"{volumeVariable}.heigth", gateObject, "Height")
                result += ExportOpenGate10._addTextInput(f"{volumeVariable}.radius", gateObject, "Radius")
            case "cone":
                result += ExportOpenGate10._addTextInput(f"{volumeVariable}.rmax1", gateObject, "Eternal Radius 1")
                result += ExportOpenGate10._addTextInput(f"{volumeVariable}.rmax2", gateObject, "Eternal Radius 2")
                result += ExportOpenGate10._addTextInput(f"{volumeVariable}.rmin1", gateObject, "Internal Radius 1")
                result += ExportOpenGate10._addTextInput(f"{volumeVariable}.rmin2", gateObject, "Internal Radius 2")
                result += ExportOpenGate10._addTextInput(f"{volumeVariable}.sphi", gateObject, "Start Phi Angle")
                result += ExportOpenGate10._addTextInput(f"{volumeVariable}.dphi", gateObject, "Phi Angular Span")
                result += f"{volumeVariable}.dz = {gateObject.param["Heigth"].valueList[0]} * gate.g4_units.{gateObject.param["Heigth"].unitList[gateObject.param["Heigth"].defaultUnitIndex]} / 2.0\n"

            # TODO : Find what is the closest shape to a polyhedra
            case "polyhedra":
                pass
            case "sphere":
                result += ExportOpenGate10._addTextInput(f"{volumeVariable}.rmin", gateObject, "Internal Radius")
                result += ExportOpenGate10._addTextInput(f"{volumeVariable}.rmax", gateObject, "External Radius")
                result += ExportOpenGate10._addTextInput(f"{volumeVariable}.sphi", gateObject, "Start Phi Angle")
                result += ExportOpenGate10._addTextInput(f"{volumeVariable}.dphi", gateObject, "Phi Angular Span")
                result += ExportOpenGate10._addTextInput(f"{volumeVariable}.stheta", gateObject, "Start Theta Angle")
                result += ExportOpenGate10._addTextInput(f"{volumeVariable}.dtheta", gateObject, "Theta Angular Span")

            case "cylinder":
                result += ExportOpenGate10._addTextInput(f"{volumeVariable}.rmin", gateObject, "Internal Radius")
                result += ExportOpenGate10._addTextInput(f"{volumeVariable}.rmax", gateObject, "External Radius")
                result += f"{volumeVariable}.dz = {gateObject.param["Heigth"].valueList[0] * 2} * gate.g4_units.{gateObject.param["Heigth"].unitList[gateObject.param["Heigth"].defaultUnitIndex]}\n"
                result += ExportOpenGate10._addTextInput(f"{volumeVariable}.sphi", gateObject, "Start Phi Angle")
                result += ExportOpenGate10._addTextInput(f"{volumeVariable}.dphi", gateObject, "Phi Angular Span")

            case "tet-mesh-box":
                result += ExportOpenGate10._addSelectInput(f"{volumeVariable}.file_name", gateObject, "Path to .ele File")
                result += ExportOpenGate10._addDropdownInput(f"{volumeVariable}.size_units", gateObject, "Unit of Length")

        ### Add Material
        result += ExportOpenGate10._addDropdownInput(f"{volumeVariable}.material", gateObject, "Set Material")

        ### Add Placement parameters
        result += ExportOpenGate10._addTextInput(f"{volumeVariable}.translation", gateObject, "Set Translation")

        match gateObject.param["Rotation Axis"].valueList[0]:
            case "X":
                axis = [1, 0, 0]
                result += f"{volumeVariable}.rotation = [Rotation.from_rotvec({gateObject.param["Rotation Angle"].valueList[0]} * gate.g4_units.{gateObject.param["Rotation Angle"].unitList[gateObject.param["Rotation Angle"].defaultUnitIndex]} * axis).as_matrix()]\n"
            case "Y":
                axis = [0, 1, 0]
                result += f"{volumeVariable}.rotation = [Rotation.from_rotvec({gateObject.param["Rotation Angle"].valueList[0]} * gate.g4_units.{gateObject.param["Rotation Angle"].unitList[gateObject.param["Rotation Angle"].defaultUnitIndex]} * axis).as_matrix()]\n"
            case "Z":
                axis = [0, 0, 1]
                result += f"{volumeVariable}.rotation = [Rotation.from_rotvec({gateObject.param["Rotation Angle"].valueList[0]} * gate.g4_units.{gateObject.param["Rotation Angle"].unitList[gateObject.param["Rotation Angle"].defaultUnitIndex]} * axis).as_matrix()]\n"

        ### Add Visual Effects
        result += ExportOpenGate10._addDropdownInput(f"{volumeVariable}.color", gateObject, "Color")
        if gateObject.param["Line Style"].valueList[0] != "unbroken":
            result += f"{volumeVariable}.style = \"wireframe\"\n"

        return result


    @staticmethod
    def _addSource(gateObject: GateObjectInterface, tab: str) -> str:
        result = ""
        sourceVariable = f"{tab}source_{gateObject.name}"
        sourceTranslation = {
            "gps": "GenericSource",
            "pencil_beam": "IonPencilBeamSource",
            "tps_pencil_beam": "TreatmentPlanPBSource",
            "fast_i124": "fastI124", # Check if the source is really that
            "fast_y90": "fastY90",
            "extended": "PositroniumSource"
        }
        sourceType = sourceTranslation[gateObject.param["Source Type"].valueList[0]]
        volumeAttached = gateObject.param["Attach to volume"].valueList[0]

        result += f"{sourceVariable} = sim.add_source(\"{sourceType}\", \"{gateObject.name}\")\n"

        match sourceType:
            case "GenericSource":
                result += ExportOpenGate10._addTextInput(f"{sourceVariable}.activity", gateObject, "Activity")
                result += f"{sourceVariable}.attached_to = \"{volumeAttached}\"\n"
                particle = gateObject.param["Particle"].valueList[0]
                if particle == "user defined":
                    result += f"{sourceVariable}.particle = \"ion {gateObject.param["User Defined Ion(Z,A,Q,E_keV)"].valueList[0]} {gateObject.param["User Defined Ion(Z,A,Q,E_keV)"].valueList[1]}\"\n"
                else:
                    result += f"{sourceVariable}.particle = \"{particle}\"\n"
                
                match gateObject.param["Domain"].valueList[0]:
                    case "Point" | "Beam":
                        # Treat the shape as if it is a point
                        result += f"{sourceVariable}.position.type = \"point\"\n"
                    case "Surface" | "Volume":
                        match gateObject.param["Shape"].valueList[0]:
                            case "Sphere" | "Ellipsoid":
                                # Treat the shape as if it is a sphere
                                result += f"{sourceVariable}.position.type = \"sphere\"\n"
                                result += ExportOpenGate10._addTextInput(f"{sourceVariable}.position.radius", gateObject, "Radius")
                                
                            case "Cylinder":
                                # Treat the shape as if it is a cylinder
                                result += f"{sourceVariable}.position.type = \"cylinder\"\n"
                                result += ExportOpenGate10._addTextInput(f"{sourceVariable}.position.radius", gateObject, "Radius")
                                result += ExportOpenGate10._addTextInput(f"{sourceVariable}.position.dz", gateObject, "Half z")
                                
                            case "Para":
                                # Treat the shape as if it is a box
                                result += f"{sourceVariable}.position.type = \"box\"\n"
                                result += f"{sourceVariable}.position.size[0] = {gateObject.param["Half x"].valueList[0]} * gate.g4_units.{gateObject.param["Half x"].unitList[gateObject.param["Half x"].defaultUnitIndex]} * 2.0\n"
                                result += f"{sourceVariable}.position.size[1] = {gateObject.param["Half y"].valueList[0]} * gate.g4_units.{gateObject.param["Half y"].unitList[gateObject.param["Half y"].defaultUnitIndex]} * 2.0\n"
                                result += f"{sourceVariable}.position.size[2] = {gateObject.param["Half z"].valueList[0]} * gate.g4_units.{gateObject.param["Half z"].unitList[gateObject.param["Half z"].defaultUnitIndex]} * 2.0\n"

                    case "Plane":
                        match gateObject.param["Shape"].valueList[0]:
                            case "Circle", "Annulus", "Ellipsoid":
                                # Treat the shape as if it is a disc
                                result += f"{sourceVariable}.position.type = \"cylinder\"\n"
                                result += ExportOpenGate10._addTextInput(f"{sourceVariable}.position.radius", gateObject, "Radius")
                            case _:
                                # Treat the shape as if it is a point
                                result += f"{sourceVariable}.position.type = \"point\"\n"


                result += ExportOpenGate10._addInput(f"{sourceVariable}.position.translation", gateObject, "Position (x,y,z)")
                
                # Particle initial direction
                match gateObject.param["Angular type"].valueList[0]:
                    case "iso":
                        result += f"{sourceVariable}.direction.type = \"iso\"\n"
                        result += ExportOpenGate10._addTextInput(f"{sourceVariable}.direction.theta[0]", gateObject, "Min theta")
                        result += ExportOpenGate10._addTextInput(f"{sourceVariable}.direction.theta[1]", gateObject, "Max theta")
                        result += ExportOpenGate10._addTextInput(f"{sourceVariable}.direction.phi[0]", gateObject, "Min phi")
                        result += ExportOpenGate10._addTextInput(f"{sourceVariable}.direction.phi[1]", gateObject, "Max phi")

                result += ExportOpenGate10._addTextInput(f"{sourceVariable}.half_life", gateObject, "Half-life")

                # Energy Definition
                match gateObject.param["Energy distribution"].valueList[0]:
                    case "Mono":
                        result += f"{sourceVariable}.energy.type = \"mono\"\n"
                        result += ExportOpenGate10._addTextInput(f"{sourceVariable}.energy.mono", gateObject, "Mono energy")

                        


            case "IonPencilBeamSource":
                result += f"{sourceVariable}.energy.type = \"mono\"\n"
                result += ExportOpenGate10._addTextInput(f"{sourceVariable}.energy.mono", gateObject, "Mean Energy")

                particle = gateObject.param["Particle"].valueList[0]
                if particle == "user defined":
                    result += f"{sourceVariable}.particle = \"ion {gateObject.param["User Defined Ion(Z,A,Q,E_keV)"].valueList[0]} {gateObject.param["User Defined Ion(Z,A,Q,E_keV)"].valueList[1]}\"\n"
                else:
                    result += f"{sourceVariable}.particle = \"{particle}\"\n"

                result += f"{sourceVariable}.position.translation[0] = {gateObject.param["Centre (x,y,z)"].valueList[0]} * gate.g4_units.{gateObject.param["Centre (x,y,z)"].unitList[gateObject.param["Centre (x,y,z)"].defaultUnitIndex]}\n"
                result += f"{sourceVariable}.position.translation[1] = {gateObject.param["Centre (x,y,z)"].valueList[1]} * gate.g4_units.{gateObject.param["Centre (x,y,z)"].unitList[gateObject.param["Centre (x,y,z)"].defaultUnitIndex]}\n"
                result += f"{sourceVariable}.position.translation[2] = {gateObject.param["Centre (x,y,z)"].valueList[2]} * gate.g4_units.{gateObject.param["Centre (x,y,z)"].unitList[gateObject.param["Centre (x,y,z)"].defaultUnitIndex]}\n"

                result += ExportOpenGate10._addTextInput(f"{sourceVariable}.number_of_primaries", gateObject, "Total Number of Primaries")

                result += ExportOpenGate10._addTextInput(f"{sourceVariable}.direction.partPhSp_x[0]", gateObject, "Sigma X")
                result += ExportOpenGate10._addTextInput(f"{sourceVariable}.direction.partPhSp_x[1]", gateObject, "Sigma Theta")
                result += f"{sourceVariable}.direction.partPhSp_x[2] = {gateObject.param["Emittance X-Theta (mm*mrad)"].valueList[0]} * gate.g4_units.mm * gate.g4_units.mrad\n"
                #result += ExportOpenGate10._addTextInput(f"{sourceVariable}.direction.partPhSp_x[3]", gateObject, "Sigma ")
                result += ExportOpenGate10._addTextInput(f"{sourceVariable}.direction.partPhSp_y[0]", gateObject, "Sigma Y")
                result += ExportOpenGate10._addTextInput(f"{sourceVariable}.direction.partPhSp_y[1]", gateObject, "Sigma Phi")
                result += f"{sourceVariable}.direction.partPhSp_y[2] = {gateObject.param["Emittance Y-Phi (mm*mrad)"].valueList[0]} * gate.g4_units.mm * gate.g4_units.mrad\n"
                #result += ExportOpenGate10._addTextInput(f"{sourceVariable}.direction.partPhSp_y[3]", gateObject, "Sigma X")


            case "TreatmentPlanPBSource":
                pass
            case "fastI124":
                pass
            case "fastY90":
                pass
            case "PositroniumSource":
                pass
    

        
        result += f"{sourceVariable}.visualization.count = {gateObject.param["Visualize (count, px)"].valueList[0]}\n"
        result += f"{sourceVariable}.visualization.size = {gateObject.param["Visualize (count, px)"].valueList[1]}\n"
        result += f"{sourceVariable}.visualization.color = \"{gateObject.param["Visualize (color)"].valueList[0]}\"\n"

        return result

    @staticmethod
    def _addActor(gateObject: GateObjectInterface, tab: str) -> str:
        result = ""
        actorVariable = f"{tab}actor_{gateObject.name}"
        actorType = gateObject.param["Actor Type"]

        match actorType:
            case "SimulationStatisticActor":
                result += f"{actorVariable} = sim.add_actor('SimulationStatisticsActor', '{actorVariable}')\n"
                result += ExportOpenGate10._addInput(f"{actorVariable}.attached_to", gateObject, "Volume Attached To")
                result += f"{tab}# Unable to set the priority parameter\n"
                result += f"{tab}# Unable to set the track_structure_em_physics parameter\n"
                result += f"{tab}# Unable to set the track_type_flag parameter\n"
                

            case "EmCalculatorActor":
                result += f"{tab}# The EmCalculatorActor is not available in OpenGATE 10 configuration\n"

            case "DoseActor":
                result += f"{actorVariable} = sim.add_actor('DoseActor', '{actorVariable}')\n"
                result += ExportOpenGate10._addInput(f"{actorVariable}.attached_to", gateObject, "Volume Attached To")
                result += ExportOpenGate10._addInput(f"{actorVariable}.counts.active", gateObject, "Enable Number Of Hits")
                result += ExportOpenGate10._addInput(f"{actorVariable}.dose.active", gateObject, "Enable Dose")
                result += f"{tab}# Unable to set the dose_calc_on_the_fly parameter\n"
                result += ExportOpenGate10._addInput(f"{actorVariable}.dose_uncertainty.active", gateObject, "Enable Uncertainty Dose")
                result += f"{tab}# Unable to set the density parameter\n"
                result += ExportOpenGate10._addInput(f"{actorVariable}.edep.active", gateObject, "Enable Edep")
                result += ExportOpenGate10._addInput(f"{actorVariable}.edep_uncertainty.active", gateObject, "Enable Uncertainty Edep")
                result += f"{tab}# Unable to set the fast_SPR_calculation parameter\n"
                result += ExportOpenGate10._addInput(f"{actorVariable}.hit_type", gateObject, "Hit Type")
                result += f"{tab}# Unable to set the output_coordinate_system parameter\n"
                result += ExportOpenGate10._addInput(f"{actorVariable}.output_filename", gateObject, "File Output")
                result += f"{tab}# Unable to set the priority parameter\n"
                result += f"{tab}# Unable to set the reference_energy_SPR parameter\n"
                result += f"{tab}# Unable to set the repeated_volume_index parameter\n"
                result += f"{tab}# Unable to set the rotation parameter\n"
                if gateObject.param["Enable Dose To Water"].valueList[0]:
                    result += f"{actorVariable}.score_in = 'G4_WATER'\n"
                else:
                    result += f"{tab}# Unable to set the score_in parameter\n"
                result += ExportOpenGate10._addInput(f"{actorVariable}.size", gateObject, "Size of the Matrix")
                result += ExportOpenGate10._addInput(f"{actorVariable}.spacing", gateObject, "Size of the Voxel")
                result += ExportOpenGate10._addInput(f"{actorVariable}.square.active", gateObject, "Enable Squared Dose")
                result += f"{tab}# Unable to set the ste_of_mean_unbiased parameter\n"
                result += f"{tab}# Unable to set the track_structure_em_physics parameter\n"
                result += f"{tab}# Unable to set the transition_energy_SPR parameter\n"
                result += ExportOpenGate10._addInput(f"{actorVariable}.translation", gateObject, "Set Position")
                result += f"{tab}# Unable to set the uncertainty_first_check_after_n_events parameter\n"
                result += f"{tab}# Unable to set the uncertainty_goal parameter\n"
                result += f"{tab}# Unable to set the uncertainty_overshoot_factor_N_events parameter\n"
                result += f"{tab}# Unable to set the uncertainty_top_voxels_count parameter\n"
                result += f"{tab}# Unable to set the uncertainty_voxel_edep_threshold parameter\n"


            case "TetMeshDoseActor":
                result += f"{tab}# The TetMeshDoseActor is not available in OpenGATE 10 configuration\n"

            case "BioDoseActor":
                # Is the RBEActor for the OpenGATE 10

                result += f"{actorVariable} = sim.add_actor('RBEActor', '{actorVariable}')\n"
                result += f"{tab}# Unable to set the D_cut parameter\n"
                result += f"{tab}# Unable to set the F_clin parameter\n"
                result += ExportOpenGate10._addInput(f"{actorVariable}.alpha_0", gateObject, "Alpha Ref")
                result += ExportOpenGate10._addInput(f"{actorVariable}.alpha_mix.active", gateObject, "Enable Alpha Mix")
                result += ExportOpenGate10._addInput(f"{actorVariable}.attached_to", gateObject, "Volume Attached To")
                result += ExportOpenGate10._addInput(f"{actorVariable}.beta_ref", gateObject, "Beta Ref")
                result += ExportOpenGate10._addInput(f"{actorVariable}.beta_mix.active", gateObject, "Enable Beta Mix")
                result += ExportOpenGate10._addInput(f"{actorVariable}.cell_type", gateObject, "Set Cell Line")
                result += f"{tab}# Unable to set the energy_per_nucleon parameter\n"
                result += f"{tab}# Unable to set the hit_type parameter\n"
                result += f"{tab}# Unable to set the lookup_table_path parameter\n"
                result += f"{tab}# Unable to set the model parameter\n"
                result += f"{tab}# Unable to set the output_coordinate_system parameter\n"
                result += f"{tab}# Unable to set the priority parameter\n"
                result += f"{tab}# Unable to set the r_nucleus parameter\n"
                result += ExportOpenGate10._addInput(f"{actorVariable}.rbe.active", gateObject, "Enable RBE")
                result += ExportOpenGate10._addInput(f"{actorVariable}.rbe_dose.active", gateObject, "Enable Dose")
                result += f"{tab}# Unable to set the repeated_volume_index parameter\n"
                result += f"{tab}# Unable to set the rotation parameter\n"
                result += f"{tab}# Unable to set the score_in parameter\n"
                result += f"{tab}# Unable to set the size parameter\n"
                result += f"{tab}# Unable to set the spacing parameter\n"
                result += f"{tab}# Unable to set the track_structure_em_physics parameter\n"
                result += f"{tab}# Unable to set the translation parameter\n"
                result += f"{tab}# Unable to set the write_RBE_dose_image parameter\n"

                
            case "KillActor":
                result += f"{actorVariable} = sim.add_actor('KillActor', '{actorVariable}')\n"
                result += ExportOpenGate10._addInput(f"{actorVariable}.attached_to", gateObject, "Volume Attached To")
                result += f"{tab}# Unable to set the priority parameter\n"
                result += f"{tab}# Unable to set the track_structure_em_physics parameter\n"

            case "StopOnScriptActor":
                result += f"{tab}# The StopOnScriptActor is not available in OpenGATE 10 configuration\n"

            case "TrackLengthActor":
                result += f"{tab}# The TrackLengthActor is not available in OpenGATE 10 configuration\n"

            case "EnergySpectrumActor":
                result += f"{tab}# The EnergySpectrumActor is not available in OpenGATE 10 configuration\n"

            case "ProductionAndStoppingActor":
                result += f"{tab}# The ProductionAndStoppingActor is not available in OpenGATE 10 configuration\n"

            case "SecondaryProductionActor":
                result += f"{tab}# The SecondaryProductionActor is not available in OpenGATE 10 configuration\n"

            case "StoppingPowerActor":
                result += f"{tab}# The StoppingPowerActor is not available in OpenGATE 10 configuration\n"

            case "ParticleInVolumeActor":
                result += f"{tab}# The ParticleInVolumeActor is not available in OpenGATE 10 configuration\n"

            case "QvalueActor":
                result += f"{tab}# The QvalueActor is not available in OpenGATE 10 configuration\n"

            case "CrossSectionProductionActor":
                result += f"{tab}# The CrossSectionProductionActor is not available in OpenGATE 10 configuration\n"

            case "WashOutActor":
                result += f"{tab}# The WashOutActor is not available in OpenGATE 10 configuration\n"

            case "FluenceActor":
                result += f"{actorVariable} = sim.add_actor('FluenceActor', '{actorVariable}')\n"
                result += ExportOpenGate10._addInput(f"{actorVariable}.attached_to", gateObject, "Volume Attached To")
                result += ExportOpenGate10._addInput(f"{actorVariable}.hit_type", gateObject, "Hit Type")
                result += f"{tab}# Unable to set the output_coordinate_system parameter\n"
                result += f"{tab}# Unable to set the priority parameter\n"
                result += f"{tab}# Unable to set the repeated_volume_index parameter\n"
                result += f"{tab}# Unable to set the rotation parameter\n"
                result += f"{tab}# Unable to set the score_by_process parameter\n"
                result += ExportOpenGate10._addInput(f"{actorVariable}.size", gateObject, "Size of the Matrix")                
                result += ExportOpenGate10._addInput(f"{actorVariable}.spacing", gateObject, "Size of the Voxel")      
                result += f"{tab}# Unable to set the track_structure_em_physics parameter\n"          
                result += ExportOpenGate10._addInput(f"{actorVariable}.translation", gateObject, "Set Position")                


            case "TLEDoseActor":
                result += f"{actorVariable} = sim.add_actor('TLEDoseActor', '{actorVariable}')\n"
                result += ExportOpenGate10._addInput(f"{actorVariable}.attached_to", gateObject, "Volume Attached To")
                result += f"{tab}# Unable to set the database parameter\n"
                result += ExportOpenGate10._addInput(f"{actorVariable}.dose.active", gateObject, "Enable Dose")
                result += ExportOpenGate10._addInput(f"{actorVariable}.edep.active", gateObject, "Enable Edep")
                result += f"{tab}# Unable to set the dose_calc_on_the_fly parameter\n"
                result += f"{tab}# Unable to set the energy_min parameter\n"
                result += f"{tab}# Unable to set the fast_SPR_calculation parameter\n"
                result += ExportOpenGate10._addInput(f"{actorVariable}.hit_type", gateObject, "Hit Type")
                result += f"{tab}# Unable to set the output_coordinate_system parameter\n"
                result += ExportOpenGate10._addInput(f"{actorVariable}.output_filename", gateObject, "File Output")
                result += f"{tab}# Unable to set the priority parameter\n"
                result += f"{tab}# Unable to set the referece_energy_SPR parameter\n"
                result += f"{tab}# Unable to set the repeated_volume_index parameter\n"
                result += f"{tab}# Unable to set the rotation parameter\n"
                result += f"{tab}# Unable to set the score_in parameter\n"
                result += ExportOpenGate10._addInput(f"{actorVariable}.size", gateObject, "Size of the Matrix")
                result += ExportOpenGate10._addInput(f"{actorVariable}.spacing", gateObject, "Size of the Voxel")
                result += f"{tab}# Unable to set the split_step_in_voxels parameter\n"
                result += ExportOpenGate10._addInput(f"{actorVariable}.square.active", gateObject, "Enable Squared Dose")
                result += f"{tab}# Unable to set the ste_of_mean parameter\n"
                result += f"{tab}# Unable to set the ste_of_mean_unbiases parameter\n"
                result += f"{tab}# Unable to set the tle_threshold parameter\n"
                result += f"{tab}# Unable to set the tle_threshold_type parameter\n"
                if gateObject.param["Enable Dose To Water"].valueList[0]:
                    result += f"{actorVariable}.score_in = 'G4_WATER'\n"
                else:
                    result += f"{tab}# Unable to set the score_in parameter\n"
                result += f"{tab}# Unable to set the track_structure_em_physics parameter\n"
                result += f"{tab}# Unable to set the transition_energy_SPR parameter\n"
                result += ExportOpenGate10._addInput(f"{actorVariable}.translation", gateObject, "Set Position")
                result += ExportOpenGate10._addInput(f"{actorVariable}.dose_uncertainty.active", gateObject, "Enable Uncertainty Dose")
                result += ExportOpenGate10._addInput(f"{actorVariable}.edep_uncertainty.active", gateObject, "Enable Uncertainty Edep")
                result += f"{tab}# Unable to set the uncertainty_goal parameter\n"
                result += f"{tab}# Unable to set the uncertainty_overshoot_factor_N_events parameter\n"
                result += f"{tab}# Unable to set the uncertainty_top_voxels_count parameter\n"
                result += f"{tab}# Unable to set the uncertainty_voxel_edep_threshold parameter\n"

            case "FixedForcedDetectionActor":
                result += f"{tab}# The FixedForceDetectionActor is not available in OpenGATE 10 configuration\n"

            case "PromptGammaTLEActor":
                result += f"{tab}# The PromptGammaTLEActor is not available in OpenGATE 10 configuration\n"

            case "LETActor":
                result += f"{actorVariable} = sim.add_actor('LETActor', '{actorVariable}')\n"
                result += ExportOpenGate10._addInput(f"{actorVariable}.attached_to", gateObject, "Volume Attached To")
                if gateObject.param["Averaging Method Type"].valueList[0] == "DoseAveraged":
                    result += f"{actorVariable}.averaging_method = 'dose_average'"
                else:
                    result += f"{actorVariable}.averaging_method = 'track_average'"
                result += ExportOpenGate10._addInput(f"{actorVariable}.hit_type", gateObject, "Hit Type")
                result += f"{tab}# Unable to set the output_coordinate_system parameter\n"
                result += ExportOpenGate10._addInput(f"{actorVariable}.output_filename", gateObject, "File Output")
                result += f"{tab}# Unable to set the priority parameter\n"
                result += f"{tab}# Unable to set the repeated_volume_index parameter\n"
                result += f"{tab}# Unable to set the rotation parameter\n"
                if gateObject.param["Enable LET to Water"].valueList[0]:
                    result += f"{actorVariable}.score_in = 'G4_WATER'\n"
                else:
                    result += f"{tab}# Unable to set the score_in parameter\n"
                result += ExportOpenGate10._addInput(f"{actorVariable}.size", gateObject, "Size of the Matrix")
                result += ExportOpenGate10._addInput(f"{actorVariable}.spacing", gateObject, "Size of the Voxel")
                result += f"{tab}# Unable to set the track_structure_em_physics parameter\n"
                result += ExportOpenGate10._addInput(f"{actorVariable}.translation", gateObject, "Set Position")

            
                if gateObject.param["Enable LET to Water"].valueList[0]:
                    result += f"{actorVariable}.score_in = 'G4_WATER'"

            case "TEPCActor":
                result += f"{tab}# The TEPCActor is not available in OpenGATE 10 configuration\n"

            case "PhaseSpaceActor":
                result += f"{actorVariable} = sim.add_actor('PhaseSpaceActor', '{actorVariable}')\n"
                result += ExportOpenGate10._addInput(f"{actorVariable}.attached_to", gateObject, "Volume Attached To")
                result += f"{tab}# Unable to set the attributes parameter\n"
                result += f"{tab}# Unable to set the authorize_repeated_volumes parameter\n"
                result += f"{tab}# Unable to set the debug parameter\n"
                result += f"{tab}# Unable to set the priority parameter\n"
                if gateObject.param["Store Outgoing Particles"].valueList[0]:
                    result += f"{actorVariable}.steps_to_store = 'exiting'"
                if gateObject.param["Store All Step"].valueList[0]:
                    result += f"{actorVariable}.steps_to_store = 'all'"
                result += f"{tab}# Unable to set the store_absorbed_event parameter\n"
                # result += ExportOpenGate10._addInput(f"{actorVariable}.store_absorbed_event", gateObject, "Store Secondaries")
                result += f"{tab}# Unable to set the track_structure_em_physics parameter\n"
                
            case "ThermalActor":
                result += f"{tab}# The ThermalActor is not available in OpenGATE 10 configuration\n"

            case "NergedVolumeActor":
                result += f"{tab}# The NergedVolumeActor is not available in OpenGATE 10 configuration\n"

            case "MuMapActor":
                result += f"{tab}# The MuMapActor is not available in OpenGATE 10 configuration\n"

        return result

    @staticmethod
    def _addFilter(gateObject: GateObjectInterface, tab: str) -> str:
        result = ""
        filterVariable = f"filter_{gateObject.parent.name}"
        filterType = gateObject.param["Filter Type"].valueList[0]
        invert = ""
        if gateObject.param["Invert Filter"].valueList[0]:
            invert = f"~"

        match filterType:
            case "particuleFilter":
                pdgCodes = [f"filter_{gateObject.parent.name} == {code}" for code in gateObject.param["Particle PDG"].valueList[0]]
                pdgText = ") | (".join(pdgCodes)
                pdgText = f"({pdgText})"
                result += f"{tab}{filterVariable} = ({filterVariable}) & ({invert}{pdgText}\n"

            case "IDFilter":
                result += f"{tab}# Unable to set the particle ID (selectID for Gate 9.4) parameter\n"
                result += f"{tab}{filterVariable} = ({filterVariable}) & ({invert}({filterVariable}.ParentID == {gateObject.param["Particle Parent ID"].valueList[0]}))\n"

            case "volumeFilter":
                result += f"{tab}# The volume filter is not available in OpenGATE 10 configuration\n"

            case "energyFilter":
                unitMin = gateObject.param["Energy Minimum"].unitList[gateObject.param["Energy Minimum"].defaultUnitIndex]
                unitMax = gateObject.param["Energy Maximum"].unitList[gateObject.param["Energy Maximum"].defaultUnitIndex]
                enerMin = f"{gateObject.param["Energy Minimum"].valueList[0]} * gate.g4_units.{unitMin}\n"
                enerMax = f"{gateObject.param["Energy Maximum"].valueList[0]} * gate.g4_units.{unitMax}\n"

                filterResponse = []
                if gateObject.param["Enable Minimum"].valueList[0]:
                    filterResponse.append(f"({filterVariable}.TotalEnergyDeposit >= {enerMin})")
                if gateObject.param["Enable Maximum"].valueList[0]:
                    filterResponse.append(f"({filterVariable}.TotalEnergyDeposit) <= {enerMax})")
                result += f"{tab}{filterVariable} = ({filterVariable}) & ({invert}({" & ".join(filterResponse)}))\n"

            case "angleFilter":
                result += f"{tab}# The angle filter is not available in OpenGATE 10 configuration\n"

            case "materialFilter":
                result += f"{tab}# The material filter is not available in OpenGATE 10 configuration\n"
        
        return result

    @staticmethod
    def _addDigitizer(gateObject: GateObjectInterface, tab: str) -> str:
        result = ""
        digitizerVariable = f"{tab}digitizer_{gateObject.name}"
        digitizerType = gateObject.param["Digitizer Type"].valueList[0]
        digiCollection = gateObject.name
        digiDetector = gateObject.param["Detector Volume Path"].valueList[0].rsplit("/",1)[1]

        match digitizerType:
            case "SinglesDigitizer":
                digitizerElements = list(gateObject.children.values())
                while (len(digitizerElements) > 0):
                    digi = digitizerElements.pop(0)
                    digiVar = f"{digitizerVariable}_{digi.name}"
                    match digi.name:
                        case "adderComptPhotIdeal":
                            result += f"{tab}# The adderComptPhotIdeal digitizer is not available in OpenGATE 10 configuration\n"

                        case "adderCompton":
                            result += f"{tab}# The adderCompton digitizer is not available in OpenGATE 10 configuration\n"

                        case "adder":
                            result += f"{digiVar} = sim.add_actor('DigitizerHitsCollectionActor', '{digiVar}_Collector')\n"
                            result += ExportOpenGate10._addInput(f"{digiVar}.attached_to", digi, "Volume Attached To")
                            result += f"{tab}# Unable to set the attributes parameter\n"
                            result += f"{tab}# Unable to set the authorize_repeated_volumes parameter\n"
                            result += f"{tab}# Unable to set the clear_every parameter\n"
                            result += f"{tab}# Unable to set the debug parameter\n"
                            result += f"{tab}# Unable to set the keep_zero_edep parameter\n"
                            result += f"{tab}# Unable to set the priority parameter\n"
                            result += f"{tab}# Unable to set the track_structure_em_physics parameter\n"
                            
                            result += f"{digiVar} = sim.add_actor('DigitizerAdderActor', '{digiVar}')\n"
                            result += ExportOpenGate10._addInput(f"{digiVar}.attached_to", digi, "Volume Attached To")
                            result += f"{tab}# Unable to set the authorize_repeated_volumes parameter\n"
                            result += f"{tab}# Unable to set the clear_every parameter\n"
                            result += f"{tab}# Unable to set the group_volume parameter\n"
                            result += f"{digiVar}.input_digi_collection = '{digiCollection}'"
                            result += f"{tab}# Unable to set the number_of_hits parameter\n"
                            match digi.param["Position Policy"].valueList[0]:
                                case "energyCentroid":
                                    result += f"{digiVar}.policy = 'EnergyWeightedCentroidPosition'\n"

                                case "energyWeightedCentroid":
                                    result += f"{digiVar}.policy = 'EnergyWeightedCentroidPosition'\n"

                                case "takeEnergyWinner":
                                    result += f"{digiVar}.policy = 'EnergyWinnerPosition'\n"

                            result += ExportOpenGate10._addInput(f"{digiVar}.policy", digi, "Position Policy")
                            result += f"{tab}# Unable to set the priority parameter\n"
                            result += f"{tab}# Unable to set the skip_attributes parameter\n"
                            result += f"{tab}# Unable to set the time_difference parameter\n"
                            result += f"{tab}# Unable to set the track_structure_em_physics parameter\n"

                            
                        case "readout":
                            result += f"{digiVar} = sim.add_actor('DigitizerReadoutActor', '{digiVar}')\n"
                            result += ExportOpenGate10._addInput(f"{digiVar}.attached_to", digi, "Volume Attached To")
                            result += f"{tab}# Unable to set the attributes parameter\n"
                            result += f"{tab}# Unable to set the authorize_repeated_volumes parameter\n"
                            result += f"{tab}# Unable to set the clear_every parameter\n"
                            result += f"{tab}# Unable to set the discretize_volume parameter\n"
                            result += f"{tab}# Unable to set the group_volume parameter\n"
                            result += f"{digiVar}.input_digi_collection = '{digiCollection}'"
                            match digi.param["Position Policy"].valueList[0]:
                                case "takeEnergyCentroid":
                                    result += f"{digiVar}.policy = 'EnergyWeightedCentroidPosition'\n"
                            
                                case "takeEnergyWinner":
                                    result += f"{digiVar}.policy = 'EnergyWinnerPosition'\n"
                            result += f"{tab}# Unable to set the priority parameter\n"
                            result += f"{tab}# Unable to set the skip_attributes parameter\n"
                            result += f"{tab}# Unable to set the time_difference parameter\n"

                        case "energyResolution":
                            # Not entirely sure that the DigitizerBlurringActor is the equivilent for this one
                            result += f"{digiVar} = sim.add_actor('DigitizerBlurringActor', '{digiVar}')\n"
                            result += ExportOpenGate10._addInput(f"{digiVar}.attached_to", digi, "Volume Attached To")
                            result += f"{tab}# Unable to set the authorize_repeated_volumes parameter\n"
                            result += f"{tab}# Unable to set the blur_attributes parameter\n"
                            if digi.param["User linear law"]:
                                result += f"{digiVar}.blur_method = 'Linear'\n"
                            else:
                                result += f"{tab}# Unable to set the blur_attributes parameter\n"
                            result += ExportOpenGate10._addInput(f"{digiVar}.blur_reference_value", digi, "Energy of Reference")
                            result += f"{tab}# Unable to set the blur_resolution parameter\n"
                            result += f"{tab}# Unable to set the blur_sigma parameter\n"
                            result += f"{tab}# Unable to set the blur_slope parameter\n"
                            result += f"{tab}# Unable to set the clear_every parameter\n"
                            result += f"{digiVar}.input_digi_collection = '{digiCollection}'"
                            result += f"{tab}# Unable to set the priority parameter\n"
                            result += f"{tab}# Unable to set the skip_attributes parameter\n"
                            result += f"{tab}# Unable to set the track_structure_em_physics parameter\n"



                        case "timeResolution":
                            result += f"{tab}# The timeResolution digitizer is not available in OpenGATE 10 configuration\n"

                        case "spatialResolution":
                            result += f"{digiVar} = sim.add_actor('DigitizerSpatialBlurringActor', '{digiVar}')\n"
                            result += ExportOpenGate10._addInput(f"{digiVar}.attached_to", digi, "Volume Attached To")
                            result += f"{tab}# Unable to set the authorize_repeated_volumes parameter\n"
                            result += f"{tab}# Unable to set the blur_attributes parameter\n"
                            if digi.param["User linear law"]:
                                result += f"{digiVar}.blur_method = 'Linear'\n"
                            else:
                                result += f"{tab}# Unable to set the blur_attributes parameter\n"
                            result += ExportOpenGate10._addInput(f"{digiVar}.blur_reference_value", digi, "Energy of Reference")
                            result += f"{tab}# Unable to set the blur_resolution parameter\n"
                            result += f"{tab}# Unable to set the blur_sigma parameter\n"
                            result += f"{tab}# Unable to set the blur_slope parameter\n"
                            result += f"{tab}# Unable to set the clear_every parameter\n"
                            result += f"{digiVar}.input_digi_collection = '{digiCollection}'"
                            result += f"{tab}# Unable to set the priority parameter\n"
                            result += f"{tab}# Unable to set the skip_attributes parameter\n"
                            result += f"{tab}# Unable to set the track_structure_em_physics parameter\n"

                        case "energyFraming":
                            result += f"{digiVar} = sim.add_actor('DigitizerEnergyWindowsActor', '{digiVar}')\n"
                            result += ExportOpenGate10._addInput(f"{digiVar}.attached_to", digi, "Volume Attached To")
                            result += f"{tab}# Unable to set the attributes parameter\n"
                            result += f"{tab}# Unable to set the authorize_repeated_volumes parameter\n"
                            result += f"{tab}# Unable to set the channels parameter\n"
                            result += f"{digiVar}.input_digi_collection = '{digiCollection}'"
                            result += f"{tab}# Unable to set the priority parameter\n"
                            result += f"{tab}# Unable to set the skip_attributes parameter\n"
                            result += f"{tab}# Unable to set the track_structure_em_physics parameter\n"


                        case "clustering":
                            result += f"{tab}# The clustering digitizer is not available in OpenGATE 10 configuration\n"

                        case "efficiency":
                            result += f"{digiVar} = sim.add_actor('DigitizerEfficiencyActor', '{digiVar}')\n"
                            result += ExportOpenGate10._addInput(f"{digiVar}.attached_to", digi, "Volume Attached To")
                            result += f"{tab}# Unable to set the attributes parameter\n"
                            result += f"{tab}# Unable to set the authorize_repeated_volumes parameter\n"
                            result += f"{tab}# Unable to set the clear_every parameter\n"
                            result += f"{tab}# Unable to set the efficiency parameter\n"
                            result += f"{digiVar}.input_digi_collection = '{digiCollection}'"
                            result += f"{tab}# Unable to set the priority parameter\n"
                            result += f"{tab}# Unable to set the skip_attributes parameter\n"
                            result += f"{tab}# Unable to set the track_structure_em_physics parameter\n"
                            

                        case "pileup":
                            result += f"{digiVar} = sim.add_actor('DigitizerPileupActor', '{digiVar}')\n"
                            result += ExportOpenGate10._addInput(f"{digiVar}.attached_to", digi, "Volume Attached To")
                            result += f"{tab}# Unable to set the attribute_policy parameter\n"
                            result += f"{tab}# Unable to set the authorize_repeated_volumes parameter\n"
                            result += f"{tab}# Unable to set the clear_every parameter\n"
                            result += ExportOpenGate10._addInput(f"{digiVar}.group_volume", digi, "Pile Up Volume")
                            result += f"{digiVar}.input_digi_collection = '{digiCollection}'"
                            result += f"{tab}# Unable to set the position_attribution_policy parameter\n"
                            result += f"{tab}# Unable to set the priority parameter\n"
                            result += f"{tab}# Unable to set the skip_attributes parameter\n"
                            result += f"{tab}# Unable to set the sorting_buffer_size parameter\n"
                            result += f"{tab}# Unable to set the sorting_time parameter\n"
                            result += f"{tab}# Unable to set the thread_sync_enabled parameter\n"
                            result += ExportOpenGate10._addInput(f"{digiVar}.time_window", digi, "Pile Up Time")
                            result += f"{tab}# Unable to set the time_window_policy parameter\n"
                            result += f"{tab}# Unable to set the track_structure_em_physics parameter\n"

                        case "deadtime":
                            result += f"{digiVar} = sim.add_actor('DigitizerDeadTimeActor', '{digiVar}')\n"
                            result += ExportOpenGate10._addInput(f"{digiVar}.attached_to", digi, "Volume Attached To")
                            result += f"{tab}# Unable to set the attributes parameter\n"
                            result += f"{tab}# Unable to set the authorize_repeated_volumes parameter\n"
                            result += f"{tab}# Unable to set the clear_every parameter\n"
                            result += ExportOpenGate10._addInput(f"{digiVar}.dead_time", digi, "Dead Time")
                            result += ExportOpenGate10._addInput(f"{digiVar}.group_volume", digi, "Detector Volume")
                            result += f"{digiVar}.input_digi_collection = '{digiCollection}'"
                            if digi.param["Mode Selection"].valueList[0] == "paralysable":
                                result += f"{digiVar}.policy = 'Paralyzable'"
                            else:
                                result += f"{digiVar}.policy = 'NonParalyzable'"
                            result += f"{tab}# Unable to set the priority parameter\n"
                            result += f"{tab}# Unable to set the skip_attributes parameter\n"
                            result += f"{tab}# Unable to set the sorting_buffer_size parameter\n" # Does not have the proper units handling
                            result += f"{tab}# Unable to set the sorting_time parameter\n" # Does not have the proper units handling
                            result += f"{tab}# Unable to set the thread_sync_enabled parameter\n" # Does not have the proper units handling
                            result += f"{tab}# Unable to set the track_structure_em_physics parameter\n"

                        case "noise":
                            result += f"{tab}# The noise digitizer is not available in OpenGATE 10 configuration\n"

                        case "merger":
                            result += f"{tab}# The merger digitizer is not available in OpenGATE 10 configuration\n"

                        case "intrinsicResolution":
                            result += f"{tab}# The intrinsicResolution digitizer is not available in OpenGATE 10 configuration\n"

                        case "crosstalk":
                            result += f"{tab}# The crosstalk digitizer is not available in OpenGATE 10 configuration\n"

                        case "buffer":
                            result += f"{tab}# The buffer digitizer is not available in OpenGATE 10 configuration\n"

                        case "gridDiscretizator":
                            result += f"{tab}# The gridDiscretizator digitizer is not available in OpenGATE 10 configuration\n"

                        case "doIModel":
                            result += f"{tab}# The doIModel digitizer is not available in OpenGATE 10 configuration\n"

                        case "timeDelay":
                            result += f"{tab}# The timeDelay digitizer is not available in OpenGATE 10 configuration\n"

                        case "multipleRejection":
                            result += f"{tab}# The multipleRejection digitizer is not available in OpenGATE 10 configuration\n"

                        case "virtualSegmentation":
                            result += f"{tab}# The virtualSegmentation digitizer is not available in OpenGATE 10 configuration\n"


            case "CoincidenceSorter":
                result += f"{tab}# The CoincidenceSorter digitizer is not available in OpenGATE 10 configuration\n"

        return result

    


    @staticmethod
    def _addOutput(gateObject: GateObjectInterface, tab: str) -> str:
        result = ""
        outputVariable = f"{tab}output_{gateObject.name}"
        result += f"{tab}# The output configuration needs to be specified for each actor\n"

        return result
        


    @staticmethod
    def _addAcquisition(gateObject: GateObjectInterface, tab: str) -> str:
        result = ""
        result += f"{tab}# The acquisition configuration needs to be specified for each volume it seems\n"

        return result


    @staticmethod
    def _addTextInput(variable: str, gateObject: GateObjectInterface, parameterLabel: str):

        unit = gateObject.param[parameterLabel].defaultUnitIndex
        if unit != None:
            unit = gateObject.param[parameterLabel].unitList[unit]

        if unit is None:
            response = [f"{value}" for value in gateObject.param[parameterLabel].valueList]
        else:
            response = [f"{value} * gate.g4_units.{unit}" for value in gateObject.param[parameterLabel].valueList]

        if len(response) >= 1:
            return f"{variable} = [{", ".join(response)}]\n"
        else:
            return f"{variable} = {response[0]}\n"


    @staticmethod
    def _addSelectInput(variable: str, gateObject: GateObjectInterface, parameterLabel: str):
        return f"{variable} = {gateObject.param[parameterLabel].valueList[0]}\n"

    @staticmethod
    def _addDropdownInput(variable: str, gateObject: GateObjectInterface, parameterLabel: str):
        return f"{variable} = {gateObject.param[parameterLabel].valueList[0]}\n"

    @staticmethod
    def _addCheckboxInput(variable: str, gateObject: GateObjectInterface, parameterLabel: str):
        return f"{variable} = {gateObject.param[parameterLabel].valueList[0]}\n"

    @staticmethod
    def _addInput(variable: str, gateObject: GateObjectInterface, parameterLabel: str):
        inputFunc = {
            "text": ExportOpenGate10._addTextInput,
            "select": ExportOpenGate10._addSelectInput,
            "dropdown": ExportOpenGate10._addDropdownInput,
            "checkbox": ExportOpenGate10._addCheckboxInput
        }

        return inputFunc[gateObject.param[parameterLabel].inputType](variable, gateObject, parameterLabel)
