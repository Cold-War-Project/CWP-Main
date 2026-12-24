Includes = {
	"cw/shadow.fxh"
	"cw/camera.fxh"
	"cw/utility.fxh"
	"jomini/jomini_lighting.fxh"
	"jomini/jomini_spline.fxh"
	"sharedconstants.fxh"
	"material_debug.fxh"
	"distance_fog.fxh"
	"fog_of_war.fxh"
}
VertexShader =
{
	MainCode VS_naval_route
	{
		Input = "VS_SPLINE_INPUT"
		Output = "VS_SPLINE_OUTPUT"
		Code
		[[
			PDX_MAIN
			{
				VS_SPLINE_OUTPUT Out;

				// Adjust to avoid clipping with water surface
				Input.Position += 0.05f;

				Out.UV 				= Input.UV;
				Out.Tangent 		= Input.Tangent;
				Out.Normal			= Input.Normal;
				Out.WorldSpacePos 	= Input.Position;
				Out.MaxU 			= Input.MaxU;

				Out.Position = FixProjectionAndMul( ViewProjectionMatrix, float4( Input.Position, 1.0f ) );

				return Out;
			}
		]]
	}
}

PixelShader =
{
	TextureSampler DiffuseTexture0
	{
		Ref = PdxTexture0
		MagFilter = "Linear"
		MinFilter = "Linear"
		MipFilter = "Linear"
		SampleModeU = "Wrap"
		SampleModeV = "Wrap"
	}
	TextureSampler NormalTexture0
	{
		Ref = PdxTexture1
		MagFilter = "Linear"
		MinFilter = "Linear"
		MipFilter = "Linear"
		SampleModeU = "Wrap"
		SampleModeV = "Wrap"
	}
	TextureSampler MaterialTexture0
	{
		Ref = PdxTexture2
		MagFilter = "Linear"
		MinFilter = "Linear"
		MipFilter = "Linear"
		SampleModeU = "Wrap"
		SampleModeV = "Wrap"
	}
	TextureSampler DiffuseTexture1
	{
		Ref = PdxTexture3
		MagFilter = "Linear"
		MinFilter = "Linear"
		MipFilter = "Linear"
		SampleModeU = "Wrap"
		SampleModeV = "Wrap"
	}
	TextureSampler NormalTexture1
	{
		Ref = PdxTexture4
		MagFilter = "Linear"
		MinFilter = "Linear"
		MipFilter = "Linear"
		SampleModeU = "Wrap"
		SampleModeV = "Wrap"
	}
	TextureSampler MaterialTexture1
	{
		Ref = PdxTexture5
		MagFilter = "Linear"
		MinFilter = "Linear"
		MipFilter = "Linear"
		SampleModeU = "Wrap"
		SampleModeV = "Wrap"
	}

	TextureSampler EnvironmentMap
	{
		Ref = JominiEnvironmentMap
		MagFilter = "Linear"
		MinFilter = "Linear"
		MipFilter = "Linear"
		SampleModeU = "Clamp"
		SampleModeV = "Clamp"
		Type = "Cube"
	}
	TextureSampler ShadowTexture
	{
		Ref = PdxShadowmap
		MagFilter = "Linear"
		MinFilter = "Linear"
		MipFilter = "Linear"
		SampleModeU = "Clamp"
		SampleModeV = "Clamp"
		CompareFunction = less_equal
		SamplerType = "Compare"
	}

	# CWP: the flat map is only asked for its size, the switch of the war room theme
	TextureSampler FlatmapTexture
	{
		Ref = Flatmap
		MagFilter = "Linear"
		MinFilter = "Linear"
		MipFilter = "Linear"
		SampleModeU = "Wrap"
		SampleModeV = "Clamp"
	}

	Code
	[[
		// CWP: the switch of the war room theme, as in pdxterrain.shader. Should the game not supply the
		// flat map to this effect, the size is 0, and routes stay blue in every theme.
		bool CwpWarRoom()
		{
			float2 Size;
			PdxTex2DSize( FlatmapTexture, Size );
			return Size.x > 2.3f * Size.y;
		}
	]]

	MainCode PS_naval_route
	{
		Input = "VS_SPLINE_OUTPUT"
		Output = "PDX_COLOR"
		Code
		[[

			PDX_MAIN
			{
				float2 UV = Input.UV;

				float4 Diffuse;
				float4 Material;
				float4 NormalSample;

				// Sample the textures
				// We only need to sample both texture sets when _FlatmapLerp is between 0 and 1
				if( _FlatmapLerp <= 0.0f )
				{
					Diffuse = PdxTex2D( DiffuseTexture0, UV );
					Material = PdxTex2D( MaterialTexture0, UV );
					NormalSample = PdxTex2D( NormalTexture0, UV );
				}
				else if( _FlatmapLerp >= 1.0f )
				{
					Diffuse = PdxTex2D( DiffuseTexture1, UV );
					Material = PdxTex2D( MaterialTexture1, UV );
					NormalSample = PdxTex2D( NormalTexture1, UV );
				}
				else
				{
					Diffuse = PdxTex2D( DiffuseTexture0, UV );
					Material = PdxTex2D( MaterialTexture0, UV );
					NormalSample = PdxTex2D( NormalTexture0, UV );

					Diffuse = lerp( Diffuse, PdxTex2D( DiffuseTexture1, UV ), _FlatmapLerp );
					Material = lerp( Material, PdxTex2D( MaterialTexture1, UV ), _FlatmapLerp );
					NormalSample = lerp( NormalSample, PdxTex2D( NormalTexture1, UV ), _FlatmapLerp );
				}

				// Normals
				float3 UnpackedNormalSample = UnpackRRxGNormal( NormalSample );

				MATERIAL_DEBUG_TEXTURES( Diffuse, Material, UV, DiffuseTexture0 );
				MATERIAL_DEBUG_NORMAL_MAP_ONLY( NormalSample, UnpackedNormalSample );
				float3 Tangent = normalize( Input.Tangent );
				float3 Normal = float3( 0.0f, 1.0f, 0.0f );
				float3 Bitangent = normalize( cross( Normal, Tangent ) );
				float3x3 TBN = Create3x3( Tangent, Bitangent, Normal );

				Normal = normalize( mul( UnpackedNormalSample, TBN ) );

				// Material and color
				float3 Color = Diffuse.rgb;
				MATERIAL_DEBUG_SHADED( Diffuse.rgb, Material.a, Normal );

				SMaterialProperties MaterialProps = GetMaterialProperties( Diffuse.rgb, Normal, Material.a, Material.g, Material.b );
				SLightingProperties LightingProps = GetSunLightingProperties( Input.WorldSpacePos, ShadowTexture );
				#ifndef LOW_QUALITY_SHADERS
					Color = CalculateSunLighting( MaterialProps, LightingProps, EnvironmentMap );
				#endif

				// Fog of war
				Color = lerp( ApplyFogOfWar( Color, Input.WorldSpacePos ), Color, _FlatmapLerp );

				// Distance fog
				Color = GameApplyDistanceFog( Color, Input.WorldSpacePos );

				// CWP: dark grey dashes, as on the mod's dark map of 2023 (0.33 was measured on screenshots)
				if ( _FlatmapLerp > 0.0f && CwpWarRoom() ) { Color = lerp( Color, vec3( 0.33f * dot( Color, float3( 0.2126f, 0.7152f, 0.0722f ) ) ), _FlatmapLerp ); }

				// Close fade
				Diffuse.a = FadeCloseAlpha( Diffuse.a );

				DebugReturn( Color, MaterialProps, LightingProps, EnvironmentMap );
				MATERIAL_DEBUG_APPLY( Color );
				return float4( Color.rgb, Diffuse.a );
			}
		]]
	}
}
BlendState BlendState
{
	BlendEnable = yes
	SourceBlend = "src_alpha"
	DestBlend = "inv_src_alpha"
	WriteMask = "RED|GREEN|BLUE"
}

RasterizerState RasterizerState
{
	DepthBias = -10
	#SlopeScaleDepthBias = 5
	#fillmode = wireframe
	#CullMode = none
}

DepthStencilState DepthStencilState
{
	DepthWriteEnable = no
}

Effect NavalRoute
{
	VertexShader = "VS_naval_route"
	PixelShader = "PS_naval_route"
}
