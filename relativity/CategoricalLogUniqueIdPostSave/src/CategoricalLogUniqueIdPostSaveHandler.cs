using System;
using kCura.EventHandler;
using Relativity.API;

namespace CategoricalLogUniqueIdPostSave
{
    [kCura.EventHandler.CustomAttributes.Description("Populates Categorical Log Unique ID from Artifact ID when empty")] 
    public class CategoricalLogUniqueIdPostSaveHandler : PostSaveEventHandler
    {
        private const int WorkspaceArtifactId = 3773298;
        private const int FieldArtifactId = 2874832; // Artifact ID value field
        private const int FieldCategoricalLogUniqueId = 2874833; // Categorical Log Unique ID

        public override Response Execute()
        {
            var response = new Response()
            {
                Success = true,
                Message = string.Empty
            };

            try
            {
                // Guard: only run in the specified workspace
                if (Helper.GetActiveCaseID() != WorkspaceArtifactId)
                {
                    return response;
                }

                // Get the current object's Artifact ID
                int currentArtifactId = ActiveArtifact.ArtifactID;

                // Read the current value of the Categorical Log Unique ID field
                var currentValue = ActiveArtifact.GetFieldValue(FieldCategoricalLogUniqueId);

                // Only set if null/empty
                if (currentValue == null || string.IsNullOrWhiteSpace(currentValue.ValueAsString()))
                {
                    // Get the "Artifact ID value" field's value, fallback to ActiveArtifact ID
                    var artifactIdFieldValue = ActiveArtifact.GetFieldValue(FieldArtifactId);
                    int artifactIdToSet;
                    if (artifactIdFieldValue != null && int.TryParse(artifactIdFieldValue.ValueAsString(), out var parsed))
                    {
                        artifactIdToSet = parsed;
                    }
                    else
                    {
                        artifactIdToSet = currentArtifactId;
                    }

                    // Update the field to the derived Artifact ID
                    ActiveArtifact.Fields[FieldCategoricalLogUniqueId].Value = artifactIdToSet.ToString();

                    // Persist the change
                    // In PostSave, assign to ActiveArtifact fields is sufficient; Relativity will write changes after handler
                }
            }
            catch (Exception ex)
            {
                response.Success = false;
                response.Message = $"Error populating Categorical Log Unique ID: {ex.Message}";
            }

            return response;
        }

        public override kCura.EventHandler.FieldCollection RequiredFields
        {
            get
            {
                var fields = new kCura.EventHandler.FieldCollection();
                fields.Add(new kCura.EventHandler.Field(FieldCategoricalLogUniqueId));
                fields.Add(new kCura.EventHandler.Field(FieldArtifactId));
                return fields;
            }
        }

        public override string Name => "Categorical Log Unique ID Post-Save";
    }
}
